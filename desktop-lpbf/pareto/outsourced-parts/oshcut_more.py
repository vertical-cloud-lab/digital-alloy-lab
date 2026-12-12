"""OSH Cut quotes for two pieces the flat study never saw (issue 391): MK-09g and MK-15d were added after it.

- MK-09g-F: the trapezoid gussets laser-cut from 3/8 in. 6061 plate, as the flat study did for their sibling MK-09e
  (OSH Cut has no 5/16 in. 6061). The three M5 holes in each gusset are all in its edges, so BYU drills and taps them
  on the drill press. The gusset is 9.53 thick instead of 7.94: checks_swap.py checks the extra 0.76 a side.
- MK-15d: the AE sensor hold-down as drawn, a bent strip of 0.080 in. 5052-H32 (fab/parts.py's sheet route).

OSH Cut's public REST API (https://app.oshcut.com/api/openapi.json) needs no account and no key; this uses the lean
run's client (fast-track/lean/oshcut_lean_cart.py: X-Requested-By, 2.2 s between requests, links and ids redacted).
One part per cart, so the cart's total less OSH Cut's order charge (options.csv's MP-order-oshcut-* rows) is the
part's line price. Nothing is ordered: a cart stays a draft until someone signs in and checks out.

    python desktop-lpbf/pareto/outsourced-parts/oshcut_more.py
        -> out/flat/MK-09g-F.dxf, out/flat/MK-15d.step, out/oshcut/oshcut_more.json, out/oshcut_options.csv
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys

import cadquery as cq

from common import FAB, FT, HERE, OUT, ORDER_DAY, busday_add, cal_days, d, read_csv, write_csv, num
from options import COLS, SLIP_BD, metrics, row, safety

sys.path.insert(0, str(FAB))
sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(FT / "lean"))
import parts as PT  # noqa: E402
import oshcut_lean_cart as L  # noqa: E402

SHEET_6061_375 = 79      # Aluminum 6061 T6 0.375" (3/8") in /api/v2/materials, read 2026-12-12
SHEET_5052_080 = 49      # Aluminum 5052 H32 0.08"
FLAT = OUT / "flat"


def gusset_dxf():
    import math
    pc = next(p for p in PT.mk09_gussets() if p.pid == "MK-09g")
    t = max(f.Center().y for f in pc.solid.Faces())
    face = next(f for f in pc.solid.Faces() if abs(f.Center().y - t) < 1e-6)
    pts = [(v.X, v.Z) for v in face.outerWire().Vertices()]
    cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    pts.sort(key=lambda p: math.atan2(p[1] - cz, p[0] - cx))          # the trapezoid is convex
    area = 0.5 * abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])))
    if abs(area - face.Area()) > 1e-3 * face.Area():
        raise SystemExit(f"MK-09g outline: polygon area {area:.1f} vs face {face.Area():.1f}")
    wp = cq.Workplane("XY").polyline(pts).close()
    path = FLAT / "MK-09g-F.dxf"
    cq.exporters.exportDXF(wp, str(path))
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    return path, dict(outline_mm=[(round(x, 2), round(z, 2)) for x, z in pts], area_mm2=round(area, 1),
                      size_mm=(round(max(xs) - min(xs), 2), round(max(zs) - min(zs), 2)),
                      drawn_t_mm=round(2 * t, 2), cut_t_mm=9.525)


def holddown_step():
    """MK-15d as a true sheet-metal solid. The piece's own solid is the monitoring vendor model's (sharp corners), which
    OSH Cut cannot unfold ('Volume error is too high'), so this one is built from the piece's flat pattern (pc.sheet):
    the strip bent up (tab), over (leg out) and down (leg down), both bends 90 deg at inside R = t, holes as drawn."""
    import math
    pc = PT.mk15_ae_hold_down()
    sh = pc.sheet
    t, v3 = sh["thickness"], sh["outline"][2][1]
    ba = sh["bends"][0]["allowance"]
    r = sh["bends"][0]["inside_r"]
    a = sh["bends"][0]["v"] - ba / 2                    # the tab's flat length (from its free end to the first bend)
    b = sh["bends"][1]["v"] - ba / 2 - a - ba           # the leg out's flat length
    c = v3 - (a + ba + b + ba)                          # the leg down's flat length
    w = sh["outline"][1][0] - sh["outline"][0][0]       # strip width
    k = 1 / math.sqrt(2)
    R = r + t
    c1, c2 = (t + r, a), (t + r + b, a)                # bend centers; u across, v up
    prof = (cq.Workplane("XY").moveTo(0, 0).lineTo(t, 0).lineTo(t, a)
            .threePointArc((c1[0] - r * k, a + r * k), (t + r, a + r))
            .lineTo(t + r + b, a + r)
            .threePointArc((c2[0] + r * k, a + r * k), (t + 2 * r + b, a))
            .lineTo(t + 2 * r + b, a - c).lineTo(2 * t + 2 * r + b, a - c).lineTo(2 * t + 2 * r + b, a)
            .threePointArc((c2[0] + R * k, a + R * k), (t + r + b, a + R))
            .lineTo(t + r, a + R)
            .threePointArc((c1[0] - R * k, a + R * k), (0, a))
            .close())
    solid = prof.extrude(w).val()
    (hx1, hv1, hd1), (hx2, hv2, hd2) = sh["holes"]
    tab_hole = cq.Solid.makeCylinder(hd1 / 2, 3 * t, cq.Vector(-t, hv1, w / 2 + hx1), cq.Vector(1, 0, 0))
    leg_hole = cq.Solid.makeCylinder(hd2 / 2, 3 * t, cq.Vector(t + 2 * r + b - t, (a - c) + (v3 - hv2), w / 2 + hx2),
                                     cq.Vector(1, 0, 0))
    solid = solid.cut(tab_hole).cut(leg_hole)
    vol_flat = w * v3 * t - math.pi * (hd1 ** 2 + hd2 ** 2) / 4 * t
    path = FLAT / "MK-15d.step"
    cq.exporters.export(cq.Workplane().add(solid), str(path))
    bb = solid.BoundingBox()
    return path, dict(bbox_mm=(round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)), t_mm=t, inside_r_mm=r,
                      flat_lengths_mm=dict(tab=round(a, 2), out=round(b, 2), down=round(c, 2), bend=round(ba, 3)),
                      volume_mm3=round(solid.Volume(), 1), flat_volume_mm3=round(vol_flat, 1),
                      model_bbox_mm=[round(x, 2) for x in (pc.solid.BoundingBox().xlen, pc.solid.BoundingBox().ylen,
                                                           pc.solid.BoundingBox().zlen)])


def dfm_check(path, mid):
    """OSH Cut's DFM check on a CAD file (POST /api/dfm_check, saves nothing): findings in the website's wording"""
    import time
    import requests
    wait = L.GAP - (time.time() - L._last[0])
    if wait > 0:
        time.sleep(wait)
    with open(path, "rb") as fh:
        r = requests.post(L.API + "/api/dfm_check", headers=L.HDR, timeout=300,
                          data={"materialId": str(mid), "summary": "true", "units": "mm"},
                          files={"file": (path.name, fh, "application/octet-stream")})
    L._last[0] = time.time()
    L.LOG.append(dict(method="POST", path="/api/dfm_check", http=r.status_code,
                      utc=dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")))
    last = [ln for ln in r.text.splitlines() if ln.strip() and not ln.startswith("----UPDATE----")]
    if r.status_code >= 400 or not last:
        raise RuntimeError(f"dfm_check {path.name}: HTTP {r.status_code}: {r.text[:300]}")
    return json.loads(last[-1])


def save(res):
    text = json.dumps(L.redact(res), indent=1, default=str)
    text = re.sub(r"\b[A-Z]-[0-9a-f]{8}(?:-[0-9a-f]{1,12})*", "<redacted id>", text)  # e.g. part ids in messages
    (OUT / "oshcut" / "oshcut_more.json").write_text(text)


def main(mode=""):
    FLAT.mkdir(parents=True, exist_ok=True)
    (OUT / "oshcut").mkdir(exist_ok=True)
    g_path, g_info = gusset_dxf()
    h_path, h_info = holddown_step()
    parts = [dict(pid="MK-09g", vid="MK-09g-F", file=g_path.name, path=g_path, mid=SHEET_6061_375, qty=2,
                  info=g_info, bends=0),
             dict(pid="MK-15d", vid="MK-15d", file=h_path.name, path=h_path, mid=SHEET_5052_080, qty=1,
                  info=h_info, bends=2)]
    if mode == "rows":                               # rewrite the rows from the saved record: no requests
        res = json.loads((OUT / "oshcut" / "oshcut_more.json").read_text())
    elif mode == "dfm":
        res = json.loads((OUT / "oshcut" / "oshcut_more.json").read_text())
        for p in parts:
            res["parts"][p["vid"]]["dfm_check"] = dfm_check(p["path"], p["mid"])
            res["parts"][p["vid"]]["dfm_check_read_utc"] = dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        res["log"] = res.get("log", []) + L.LOG
        save(res)
        for p in parts:
            print(p["vid"], json.dumps(res["parts"][p["vid"]]["dfm_check"])[:1500])
    else:
        res = dict(read_utc=dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), parts={}, notes=[])
        for p in parts:
            out = dict(file=p["file"], qty=p["qty"], material_sheet_id=p["mid"], geometry=p["info"])
            try:
                c = L.create([dict(pid=p["vid"], file=p["file"], path=p["path"], mid=p["mid"], qty=p["qty"])])
                if not c.get("success", True) or not c.get("order_guid"):
                    raise RuntimeError(f"cart create failed: {json.dumps(L.redact(c))[:300]}")
                pr = c["parts"][0]
                out.update(type=pr.get("type"), dfm_errors=pr.get("dfm_errors"), dfm_warnings=pr.get("dfm_warnings"),
                           warnings=pr.get("warnings"))
                s = L.summary(pr["part_id"])
                out.update(material=s.get("material"), bend_count=s.get("bend_count"), size=s.get("size"),
                           thickness_in=s.get("model_thickness_in"), part_type=s.get("part_type"),
                           n_bends=len(s.get("bends") or []), n_holes=len(s.get("holes") or []),
                           manufacturable=s.get("manufacturable"), findings=s.get("findings"))
                out["quote"] = L.quote(c["order_guid"])
            except Exception as e:                       # stop this part at the first failure; keep what was read
                out["error"] = str(e)[:400]
                res["notes"].append(f"{p['vid']}: stopped: {str(e)[:200]}")
            res["parts"][p["vid"]] = out
        res["log"] = L.LOG
        for p in parts:                                  # the DFM check in the website's wording
            try:
                res["parts"][p["vid"]]["dfm_check"] = dfm_check(p["path"], p["mid"])
            except Exception as e:
                res["notes"].append(f"{p['vid']}: dfm_check: {str(e)[:200]}")
        save(res)

    # rows: the line price is the one-part cart less OSH Cut's order charge at that lead option. The order charge is
    # its own row (MP-order-oshcut-*), which best.py adds once per order when it picks an "-oshcut-flat-" row; OSH Cut
    # has no such row for Standby, so a Standby row keeps the whole cart (charge included)
    opts = {r["option_id"]: r for r in read_csv(HERE / "options.csv")}
    fee = {k: num(opts[f"MP-order-oshcut-{k}"]["cost_exp_usd"], 0.0) for k in ("standard", "expedited", "priority-rush")}
    inv = {r["pid"]: r for r in read_csv(OUT / "inventory.csv")}
    rows = []
    for p in parts:
        o = res["parts"][p["vid"]]
        q = o.get("quote") or {}
        i = inv[p["pid"]]
        byu = 0.25 + (0.25 + 6 * 2.5 / 60 + 6 * 1.5 / 60 if p["pid"] == "MK-09g" else 0.0)  # receive; MK-09g: 6 edge
        # holes, each drilled (1.5 min, drill-press vise, from a printed template) and hand-tapped M5 (2.5 min), deburr
        for lo_ in q.get("lead_options", []):
            key = lo_["name"].lower().replace(" ", "-")
            has_fee = key in fee
            line = lo_["total_usd"] - fee.get(key, 0.0)
            ship = d(lo_["ship_date"][:10])
            arrive = busday_add(ship, 1)               # Vineyard, Utah: ground, the next business day
            ex = cal_days(ORDER_DAY, arrive)            # read on Saturday Dec 12: the dates count from Monday Dec 14
            hi = cal_days(ORDER_DAY, busday_add(arrive, SLIP_BD))
            sp, sn = safety(p["pid"], True)
            dfm = o.get("dfm_check") or {}
            extra = {"route": "flat (laser-cut" + (", bent)" if p["bends"] else ")"), "fits_quoted": True,
                     "setups": 0, "flat_removed_volume": "0 cm3 (cut profile)", "bends_found": dfm.get("bend_count"),
                     "dfm_manufacturable": dfm.get("manufacturable"), "dfm_errors": len(o.get("dfm_errors") or []),
                     "dfm_warnings": [f["title"] for f in dfm.get("findings") or []]}
            if p["pid"] == "MK-09g":
                extra["thickness"] = ("9.525 mm (3/8 in.) for 7.94 drawn (8.0 in ft_model); 0 clashes, 0 beam hits in "
                                      "S1, S2, FT-0, FT-1 (checks_swap.py g-*); nearest part 1.25 mm as drawn, kept "
                                      "with the edge holes 4.0 mm from one face (g-near)")
                extra["byu_work"] = ("6 M5 holes in the edges (3 a gusset), drilled 4.0 mm from one face (not centered) "
                                     "and hand-tapped; deburr")
            rows.append(row(
                option_id=f"MP-{p['vid']}-oshcut-" + (f"flat-{key}" if has_fee else key),
                description=(f"{p['vid']}: " + ("MK-09g's trapezoid gussets laser-cut from 3/8 in. 6061-T6 (OSH Cut "
                                                 "stocks no 5/16 in.); BYU drills and taps the 3 M5 edge holes in "
                                                 "each, 4.0 mm from the face toward the nearest part (the angle "
                                                 "bracket at y -100.6, the head's plugs at y -15), so the extra "
                                                 "1.5 mm goes to the open side" if p["pid"] == "MK-09g" else
                                                 "the AE hold-down as drawn, 0.080 in. 5052-H32, laser-cut and bent "
                                                 "twice") + f", at OSH Cut, {lo_['name']}"),
                vendor="OSH Cut", part_numbers=p["pid"], qty=p["qty"], cost_low_usd=line, cost_exp_usd=line,
                cost_high_usd=line * 1.05, lead_days_low=ex, lead_days_exp=ex, lead_days_high=hi,
                byu_hours=round(byu, 2), safety_pass=sp, safety_notes=sn,
                function_metrics=metrics(i, extra, ex),
                status="quote",
                source_url=("https://app.oshcut.com/api (public API, no account; the cart's link is left out because "
                            "it opens the cart for anyone); desktop-lpbf/pareto/outsourced-parts/out/oshcut/"
                            f"oshcut_more.json; desktop-lpbf/pareto/outsourced-parts/out/flat/{p['file']}"),
                read_utc=res["read_utc"],
                notes=(f"one-part cart ${lo_['total_usd']:.2f}" + (f" less OSH Cut's order charge "
                       f"${fee[key]:.2f} (add MP-order-oshcut-{key} once per order)" if has_fee else
                       " with the order charge in it (no Standby order row)") +
                       f"; ships {lo_['ship_date'][:10]} ({lo_.get('business_days')} business days), in hand the "
                       f"next business day; prices valid until {str(q.get('prices_valid_until', '?'))[:16]} UTC; "
                       "shipping and Utah tax at checkout (not shown)" + (
                       "; the STEP was rebuilt from fab's flat pattern (pc.sheet: 2.03 thick, 90 deg bends at inside "
                       "R 2.03), because the model's solid (mon_parts.ae_hold_down) has sharp corners that OSH Cut "
                       "cannot unfold; OSH Cut bends at its tooling's inside R 1.12 and warns of reduced flange support "
                       "at one bend (manufacturable; check the bridge's 0.5 clearance under the block's top on the "
                       "first part)" if p["pid"] == "MK-15d" else ""))))
    write_csv(OUT / "oshcut_options.csv", rows, COLS)
    for p in parts:
        o = res["parts"][p["vid"]]
        print(p["vid"], o.get("type"), "bends", o.get("bend_count"), "dfm", o.get("dfm_errors"), o.get("dfm_warnings"),
              [(x["name"], x["total_usd"], x["ship_date"]) for x in (o.get("quote") or {}).get("lead_options", [])],
              o.get("error", ""))
    print("notes:", res["notes"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
