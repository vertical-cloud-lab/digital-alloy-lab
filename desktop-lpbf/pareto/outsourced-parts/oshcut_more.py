"""OSH Cut quotes for two pieces the flat study never saw (issue 391): MK-09g and MK-15d were added after it.

- MK-09g-F: the trapezoid gussets laser-cut from 3/8 in. 6061 plate, as the flat study did for their sibling MK-09e
  (OSH Cut has no 5/16 in. 6061). The three M5 holes in each gusset are all in its edges, so BYU drills and taps them
  on the drill press. The gusset is 9.53 thick instead of 7.94: checks_swap.py checks the extra 0.76 a side.
- MK-15d: the AE sensor hold-down, a strip of 0.080 in. 5052-H32 bent twice, drawn on the vendor model's mold lines
  (mon_parts.ae_hold_down) at OSH Cut's inside radius; not fab's flat pattern, which is 8.1 mm too long
  (holddown_step).

OSH Cut's public REST API (https://app.oshcut.com/api/openapi.json) needs no account and no key; this uses the lean
run's client (fast-track/lean/oshcut_lean_cart.py: X-Requested-By, 2.2 s between requests, links and ids redacted).
One part per cart, so the cart's total less OSH Cut's order charge (options.csv's MP-order-oshcut-* rows) is the
part's line price. Nothing is ordered: a cart stays a draft until someone signs in and checks out.

    python desktop-lpbf/pareto/outsourced-parts/oshcut_more.py              # quote both, DFM-check both, write rows
    python desktop-lpbf/pareto/outsourced-parts/oshcut_more.py quote MK-15d # re-quote the parts named, keep the rest
    python desktop-lpbf/pareto/outsourced-parts/oshcut_more.py dfm          # re-run the DFM check only
    python desktop-lpbf/pareto/outsourced-parts/oshcut_more.py rows         # rewrite the rows from the saved record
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


R_OSH_5052_080 = 1.12      # OSH Cut's inside bend radius for 0.080 in. 5052 (its DFM check, 2026-12-12: "Inner bend radius
#                            1.118 mm" for this part), so the STEP is what its press brake makes


def _bridge(t, r, y0, y1, U, y_end, holes, w=10.0):
    """a strip bent up (tab), over (leg out) and down (leg down) in the model's frame: u = the model's z (0 on the AE
    face), v = the model's y (+y up), width along x centered. Mold lines: the tab's outer face at u 0 from v y0 (its free
    end) to the top's outer face at v y1; the leg out's outer face at v y1 from u 0 to U; the leg down's outer face at u
    U from v y1 down to y_end. Both bends 90 deg, inside radius r. holes: (leg, v, d), drilled across the leg."""
    import math
    k = 1 / math.sqrt(2)
    R = r + t
    c1, c2 = (R, y1 - R), (U - R, y1 - R)              # the bends' centers
    prof = (cq.Workplane("XY").moveTo(0, y0).lineTo(t, y0).lineTo(t, c1[1])
            .threePointArc((c1[0] - r * k, c1[1] + r * k), (R, y1 - t))
            .lineTo(c2[0], y1 - t)
            .threePointArc((c2[0] + r * k, c2[1] + r * k), (U - t, c2[1]))
            .lineTo(U - t, y_end).lineTo(U, y_end).lineTo(U, c2[1])
            .threePointArc((c2[0] + R * k, c2[1] + R * k), (c2[0], y1))
            .lineTo(c1[0], y1)
            .threePointArc((c1[0] - R * k, c1[1] + R * k), (0, c1[1]))
            .close())
    solid = prof.extrude(w).val().translate(cq.Vector(0, 0, -w / 2))      # sketch x = u, y = v, z = width
    for leg, v, dia in holes:
        u0 = -t if leg == "tab" else U - 2 * t
        solid = solid.cut(cq.Solid.makeCylinder(dia / 2, 3 * t, cq.Vector(u0, v, 0), cq.Vector(1, 0, 0)))
    # to the model's frame: sketch (u, v, width) -> model (x = -width, y = v, z = u): -90 deg about y (the strip is
    # symmetric across its width, so the sign of x doesn't matter)
    return solid.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), -90)


def holddown_dims():
    """the hold-down's mold lines, as cad/vendor/monitoring/mon_parts.py ae_hold_down draws them (and fab's
    mk15_ae_hold_down calls it)"""
    ae = PT.M.MOP.AE
    y_top = PT.P["blk_h"] - 14.4
    hb = ae["h"] + 1.0
    return dict(y0=ae["d"] / 2 + 0.5, y1=y_top - 0.5, U=hb + 2.0, y_end=-6.0, y_top=y_top, hb=hb)


def holddown_step():
    """MK-15d as a true sheet-metal solid on the model's mold lines. The piece's own solid is the vendor model's
    (square corners), which OSH Cut cannot unfold ('Volume error is too high'); and fab's flat pattern (pc.sheet) takes
    t off each leg at a bend where r + t is needed, so bent at r = t it comes out 2.03 longer per bend end (the top
    1.5 above the block's top instead of 0.5 under). This one keeps the model's outside faces: tab 10.25 from its foot
    to the top, leg out 34.2 from the AE face, leg down 31.1, 2.03 thick (0.080 in.), inside radius OSH Cut's 1.12;
    the M3 hole 3.2 above the tab's foot and the M4 thumbscrew's hole on the sensor's axis (as the model)."""
    pc = PT.mk15_ae_hold_down()
    g = holddown_dims()
    t = pc.sheet["thickness"]
    holes = [("tab", g["y0"] + 3.2, pc.sheet["holes"][0][2]), ("down", 0.0, pc.sheet["holes"][1][2])]
    solid = _bridge(t, R_OSH_5052_080, g["y0"], g["y1"], g["U"], g["y_end"], holes)
    path = FLAT / "MK-15d.step"
    cq.exporters.export(cq.Workplane().add(solid), str(path))
    # against fab's flat pattern, bent at its own r = t (what fab/out/dxf/MK-15d.dxf would make)
    sh = pc.sheet
    ba = sh["bends"][0]["allowance"]
    a_ = sh["bends"][0]["v"] - ba / 2
    b_ = sh["bends"][1]["v"] - ba / 2 - a_ - ba
    c_ = sh["outline"][2][1] - (a_ + ba + b_ + ba)
    R_ = sh["bends"][0]["inside_r"] + t
    fab_bent = dict(tab=round(a_ + R_, 2), out=round(b_ + 2 * R_, 2), down=round(c_ + R_, 2),
                    top_above_block_top=round(g["y0"] + a_ + R_ - g["y_top"], 2))
    # the straight legs and the flat length on these mold lines, with OSH Cut's radius (k 0.44 as fab)
    import math
    R = R_OSH_5052_080 + t
    ba_osh = math.radians(90) * (R_OSH_5052_080 + 0.44 * t)
    legs = dict(tab=g["y1"] - g["y0"] - R, out=g["U"] - 2 * R, down=g["y1"] - g["y_end"] - R)
    bb = solid.BoundingBox()
    return path, dict(t_mm=t, inside_r_mm=R_OSH_5052_080, frame="the model's (mon_parts.ae_hold_down): z 0 on the AE face",
                      mold_lines_mm=dict(tab=round(g["y1"] - g["y0"], 2), out=round(g["U"], 2),
                                         down=round(g["y1"] - g["y_end"], 2)),
                      straight_legs_mm={k: round(v, 2) for k, v in legs.items()},
                      flat_length_mm=round(sum(legs.values()) + 2 * ba_osh, 2),
                      fab_flat_length_mm=sh["outline"][2][1], fab_flat_bent_at_r_t_mm=fab_bent,
                      bbox_mm=(round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)),
                      volume_mm3=round(solid.Volume(), 1))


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


def quote_part(p, res):
    out = dict(file=p["file"], qty=p["qty"], material_sheet_id=p["mid"], geometry=p["info"],
               read_utc=dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"))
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
    except Exception as e:                           # stop this part at the first failure; keep what was read
        out["error"] = str(e)[:400]
        res["notes"].append(f"{p['vid']}: stopped: {str(e)[:200]}")
    try:
        out["dfm_check"] = dfm_check(p["path"], p["mid"])
    except Exception as e:
        res["notes"].append(f"{p['vid']}: dfm_check: {str(e)[:200]}")
    res["parts"][p["vid"]] = out


def main(mode="", only=()):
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
    elif mode == "quote":                            # re-quote the parts named, keep the others' saved records
        res = json.loads((OUT / "oshcut" / "oshcut_more.json").read_text())
        for p in parts:
            if p["vid"] in only:
                old = res["parts"].get(p["vid"])
                quote_part(p, res)
                if old and "quote" in old:
                    res.setdefault("superseded", {}).setdefault(p["vid"], []).append(
                        dict(read_utc=old.get("read_utc", res["read_utc"]), geometry=old.get("geometry"),
                             lead_options=[(o["name"], o["total_usd"], o["ship_date"])
                                           for o in old["quote"].get("lead_options", [])],
                             dfm=[f["title"] for f in (old.get("dfm_check") or {}).get("findings") or []]))
        res["log"] = res.get("log", []) + L.LOG
        save(res)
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
            quote_part(p, res)
        res["log"] = L.LOG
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
                read_utc=o.get("read_utc", res["read_utc"]),
                notes=(f"one-part cart ${lo_['total_usd']:.2f}" + (f" less OSH Cut's order charge "
                       f"${fee[key]:.2f} (add MP-order-oshcut-{key} once per order)" if has_fee else
                       " with the order charge in it (no Standby order row)") +
                       f"; ships {lo_['ship_date'][:10]} ({lo_.get('business_days')} business days), in hand the "
                       f"next business day; prices valid until {str(q.get('prices_valid_until', '?'))[:16]} UTC; "
                       "shipping and Utah tax at checkout (not shown)" + (
                       "; the STEP is the model's bridge (mon_parts.ae_hold_down: tab 10.25, leg out 34.2, leg down "
                       "31.1 outside) bent at OSH Cut's inside R 1.12 from 0.080 in. sheet, flat 69.27; not fab's flat "
                       "pattern (fab/out/dxf/MK-15d.dxf, 76.61 long), which takes t off each leg at a bend where "
                       "r + t is needed and bends 1.5 above the block's top; order from this STEP" + (
                       "; OSH Cut's DFM: " + ", ".join(f["title"] for f in (o.get("dfm_check") or {}).get("findings")
                                                      or []) if (o.get("dfm_check") or {}).get("findings") else "")
                       if p["pid"] == "MK-15d" else ""))))
    write_csv(OUT / "oshcut_options.csv", rows, COLS)
    for p in parts:
        o = res["parts"][p["vid"]]
        print(p["vid"], o.get("type"), "bends", o.get("bend_count"), "dfm", o.get("dfm_errors"), o.get("dfm_warnings"),
              [(x["name"], x["total_usd"], x["ship_date"]) for x in (o.get("quote") or {}).get("lead_options", [])],
              o.get("error", ""))
    print("notes:", res["notes"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "", tuple(sys.argv[2:]))
