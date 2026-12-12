"""OSH Cut quotes for three of the cube's (FT-1V) pieces, drawn the way the flat study drew their box siblings (issue 391).

The flat study (fast-track/flat/) redrew FT-1's made pieces as laser-cut (and bent) sheet and plate, but it left FT-1V's
own pieces machined. Three of those are box pieces at the cube's sizes, so the flat study's own builders make them:

- MK-01c-F: the cube's 245 x 245 deck from 3/8 in. 6061-T6, as flat_a.f_mk01 made the box's deck. OSH Cut taps the
  4 x M5 for the rod gland and countersinks the 4 standoff M3 from below (flat heads in place of SHCS in c'bores). The
  11 M3 for the X-LSM100B's base and the shield's foot are cut at the 2.5 tap drill and tapped by hand, because OSH Cut
  taps M3 only 9 mm deep. 9.525 thick instead of 10.0: everything on the deck sits 0.475 lower, as with the box's deck.
- MK-08f-F: the cube's hopper arm from 1/4 in. 6061-T6, as flat_b.arm_flat made the box's MK-08d. It runs from the
  hopper's end wall (hw/2 + 0.79, parts.py's v2) to the bracket's upright (rc_y - 14). Its M3 flat head goes into the
  bent bracket's tap at rc_y - 18.825, because the bracket picked for FT-1 (MK-08e, shared with the cube) is flat_b's
  bent 1/4 in. 304 L.
- MK-12b: the cube's stage shield, 0.036 in. 304 #2B bent twice, as flat_a.mk12_bent made the box's MK-12, with the
  X-LSM100B's numbers. It is one solid with OSH Cut's thickness throughout; the slot is square-ended and 17 wide to
  rc_y - 7, as on the box.

The same rules as oshcut_more.py. OSH Cut's public REST API needs no account; requests go through the lean run's client
(X-Requested-By, 2.2 s apart, links and ids redacted). There is one part per cart, and features go on through
/api/arcify/process the way oshcut_lean_cart.apply_features does it. Nothing is ordered.

    python desktop-lpbf/pareto/outsourced-parts/oshcut_cube.py            # build, quote, DFM-check, write rows
    python desktop-lpbf/pareto/outsourced-parts/oshcut_cube.py build      # build and export only (no requests)
    python desktop-lpbf/pareto/outsourced-parts/oshcut_cube.py rows       # rewrite the rows from the saved record
        -> out/flat/MK-01c-F.dxf, MK-08f-F.dxf, MK-12b.step; out/oshcut/oshcut_cube.json; out/oshcut_cube_options.csv
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys

import cadquery as cq

from common import FAB, FT, HERE, OUT, ORDER_DAY, busday_add, cal_days, d, read_csv, write_csv, num
from options import COLS, SLIP_BD, metrics, row, safety

sys.path.insert(0, str(FAB))
sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(FT / "lean"))
sys.path.insert(0, str(FT / "flat"))
import parts as PT  # noqa: E402
import oshcut_lean_cart as L  # noqa: E402
import oshcut_more as OM  # noqa: E402
import flat_a as FA  # noqa: E402
import flat_b as FB  # noqa: E402

P = PT.P
IN = 25.4
FLAT = OUT / "flat"
MID = {("6061", 0.375): 79, ("6061", 0.25): 76, ("304-2B", 0.036): 59}   # /api/v2/materials, read 2026-12-12
CSK_OD = {"M3": 7.0}           # the countersink OSH Cut cut on the flat set's M3 flat heads (0.2756 in., 90 deg)
THREAD = {"M5": "M5 x 0.8"}
TOL_IN = 0.004


# --------------------------------------------------------------------------------------------------------------------
# geometry
# --------------------------------------------------------------------------------------------------------------------
def mk01c_layer():
    """flat_a.f_mk01's recipe on the cube's deck (parts.mk01_cube)"""
    pc = PT.mk01_cube()
    x0, x1 = PT.XC - P["deck"][0] / 2, PT.XC + P["deck"][0] / 2
    y0, y1 = PT.YC - P["deck"][1] / 2, PT.YC + P["deck"][1] / 2

    def outline(t):
        s = PT.rbox(x0, x1, y0, y1, 0, t, 3.0)
        return s.cut(PT.rbox(P["ovf_x"][0] - 2, 62, -26, 26, -1, t + 1, 4.0))
    Ly = FA.plate_layer("MK-01c", "MK-01c", "Cube deck plate 245 x 245, 3/8 in.", outline, mat="6061", t_in=0.375,
                        process="laser cut, tapped, countersunk")
    Ly.hole(0.0, 0.0, "plain", "20", d=20.0)                                  # rod hole (bore r 10)
    FA.holes_from(Ly, pc, ("A", "B", "C"))
    FA.holes_from(Ly, pc, ("D", "E"), kind_map={"tap": "plain"})            # M3: cut at 2.5, tapped by hand
    for h in Ly.holes:
        if h["kind"] == "plain" and h["size"] == "M3":
            h["d"], h["size"] = FA.OSH_TAP["M3"], "2.5 (M3 tap drill)"
    return pc, Ly


def mk08f_flat():
    """flat_b.arm_flat at the cube's X-LSM100B (y rc_y), from the end wall's outside face (parts.mk08_arm v2)"""
    hw = P["hopper"][1]
    yr = P["rc_y"]
    y_tap = yr - 22.0 + FB.BR_T["t"] / 2          # the bent bracket's tap (flat_b.bracket_flat)
    f = FB.arm_flat("MK-08f", "cube's hopper arm, 1/4 in. 6061 plate", hw / 2 + PT.SHEET_T, yr - 14.0, y_tap)
    return f, y_tap


def mk08e_cube():
    """flat_b's bent MK-08e (picked for FT-1) where the cube's X-LSM100B puts it (yr = rc_y): world check only"""
    z_car = PT.L_BOX["deck_top"] + P["rc_h"]
    br, _ = FB.bracket_flat("MK-08e", "carriage bracket, bent 1/4 in. 304", P["rc_y"], z_car, P["hopper"][2], (5.0, 15.0))
    return br


def cube_geom():
    """flat_a._mk12_geom with parts.mk12('cube')'s numbers"""
    yr, x0r, half, feet = P["rc_y"], P["rc_x0"], P["rc_travel"] / 2, PT.SHIELD_FOOT_X
    ext = half - P["rc_travel"] / 2
    t = 0.036 * IN
    g = dict(yr=yr, feet=feet, x0=x0r - 78.0 - ext, x1=x0r + 88.0 + ext, y0=yr - 25.0, y1=yr + 25.0,
             sx0=x0r - half - 22.0, sx1=x0r + half + 22.0, sy0=yr - 24.0, sy1=yr - 7.0,
             t=t, ri=t, ro=2 * t, z_top=P["rc_h"] + 8.0)
    g["ys"] = g["y0"] - 1.0
    return g


def mk12b_layer():
    box_geom = FA._mk12_geom
    FA._mk12_geom = cube_geom
    try:
        Ly = FA.f_mk12()[0]
    finally:
        FA._mk12_geom = box_geom
    Ly.pid = Ly.parent = "MK-12b"
    Ly.name = "Stage shield, X-LSM100B (bent 304)"
    return Ly


def build():
    FLAT.mkdir(parents=True, exist_ok=True)
    pc01, l01 = mk01c_layer()
    p01 = FLAT / "MK-01c-F.dxf"
    FA.write_dxf(l01, p01)
    f08, y_tap = mk08f_flat()
    p08 = FLAT / "MK-08f-F.dxf"
    f08.dxf(p08)
    l12 = mk12b_layer()
    p12 = FLAT / "MK-12b.step"
    cq.exporters.export(cq.Workplane().add(l12.bent), str(p12))
    errs01, notes01 = FA.dfm_check(l01)
    errs12, notes12 = FA.dfm_check(l12)
    g = cube_geom()
    m12 = PT.mk12("cube")
    m08 = PT.mk08_arm("cube")
    bb08 = m08.solid.BoundingBox()

    def feats(Ly):
        out = []
        for h in Ly.holes:
            if h["kind"] == "tap":
                out.append(dict(x=h["x"], y=h["y"], d=Ly.cut_d(h), feat=("tap", THREAD[h["size"]])))
            elif h["kind"] == "csk":
                out.append(dict(x=h["x"], y=h["y"], d=Ly.cut_d(h),
                                feat=("csk", CSK_OD[h["size"]], 90, "bottom" if h["face"] == "bot" else "top")))
        return out
    f08_feats = [dict(x=h["u"], y=h["v"], d=h["d"], feat=("csk", CSK_OD[h["size"]], 90, "top"))
                 for h in f08.holes if h.get("csk")]
    t01 = l01.t
    bb01 = l01.base.BoundingBox()
    hand01 = sum(1 for h in l01.holes if h["kind"] == "plain" and h["size"].startswith("2.5"))
    parts = [
        dict(pid="MK-01c", vid="MK-01c-F", file=p01.name, path=p01, mid=MID[("6061", 0.375)], qty=1, bends=0,
             feats=feats(l01), bbox=(bb01.xmin, bb01.ymin, bb01.xmax, bb01.ymax), byu_h=0.25 + 15 / 60,
             byu_work="tap 11 x M3 through by hand in the cut Ø2.5 holes (15 min, as the box's deck); deburr",
             info=dict(thickness_mm=round(t01, 3), drawn_mm=P["deck_t"], flat_size_mm=l01.record()["flat_size_mm"],
                       taps=l01.counts()[0], csk=l01.counts()[1], hand_tapped_m3=hand01, dfm_errors=errs01,
                       dfm_notes=notes01,
                       volume_machined_cm3=round(pc01.solid.Volume() / 1000, 1),
                       volume_flat_cm3=round(l01.made_solid().Volume() / 1000, 1))),
        dict(pid="MK-08f", vid="MK-08f-F", file=p08.name, path=p08, mid=MID[("6061", 0.25)], qty=1, bends=0,
             feats=f08_feats, bbox=f08.geom.bounds, byu_h=0.25 + 20 / 60,
             byu_work="drill 2.5 x 8 and tap M3 x 6 the two holes in the hopper end through a drill guide (15 min, as "
                      "MK-08d); deburr (5 min)",
             info=dict(thickness_mm=round(0.25 * IN, 3), drawn_mm=8.0,
                       length_mm=round(f08.flat_size()[1], 2), machined_length_mm=round(bb08.ylen, 2),
                       csk_y_mm=round(y_tap, 3), machined_cbore_y_mm=round(P["rc_y"] - 18.0, 3),
                       dfm_notes=f08.dfm())),
        dict(pid="MK-12b", vid="MK-12b", file=p12.name, path=p12, mid=MID[("304-2B", 0.036)], qty=1, bends=2,
             feats=[], byu_h=0.25, byu_work="receive; deburr",
             info=dict(thickness_mm=round(g["t"], 3), drawn_mm=0.91, flat_size_mm=l12.record()["flat_size_mm"],
                       slot_mm=dict(x=(round(g["sx0"], 2), round(g["sx1"], 2)), y=(g["sy0"], g["sy1"]),
                                    machined_y=(P["rc_y"] - 24.0, P["rc_y"] - 10.0)),
                       bends=[dict(line=b["line"], v=b["bend_line_v_mm"], r=b["inside_r_mm"]) for b in l12.bends],
                       dfm_errors=errs12, dfm_notes=notes12,
                       volume_machined_cm3=round(m12.solid.Volume() / 1000, 2),
                       volume_flat_cm3=round(l12.bent.Volume() / 1000, 2))),
    ]
    return parts


# --------------------------------------------------------------------------------------------------------------------
# OSH Cut
# --------------------------------------------------------------------------------------------------------------------
def apply_feats(part_id, p, out):
    """tap and countersink the holes the flat design calls for, matched to the upload's holes by center and diameter"""
    if not p["feats"]:
        return
    s = L.summary(part_id)
    new = L.holes_of(s)
    units = s.get("native_units_per_inch", 25.4)
    # OSH Cut moves the upload: the outer contour's right end of its bottom edge goes to the origin. Align by that
    # contour's box (both x ends must agree)
    ob = next(c["bbox_in"] for c in s.get("other_contours") or [] if c.get("shape") == "outer")
    x0, y0, x1, y1 = p["bbox"]
    dx, dy = ob["max"]["x"] * IN - x1, ob["min"]["y"] * IN - y0
    if abs(ob["min"]["x"] * IN - x0 - dx) > 0.05 or abs(ob["max"]["y"] * IN - y1 - dy) > 0.05:
        raise RuntimeError(f"{p['vid']}: the upload's outline box does not match the drawn one")
    out["upload_shift_mm"] = (round(dx, 3), round(dy, 3))
    groups = {}
    for h in p["feats"]:
        m = [n for n in new if abs(n["center_in"]["x"] - (h["x"] + dx) / IN) < TOL_IN
             and abs(n["center_in"]["y"] - (h["y"] + dy) / IN) < TOL_IN and abs(n.get("diameter_in", 0) - h["d"] / IN) < TOL_IN]
        if len(m) != 1:
            raise RuntimeError(f"{p['vid']}: hole at ({h['x']:.2f}, {h['y']:.2f}) matched {len(m)} holes in the upload")
        groups.setdefault(h["feat"], []).append(m[0]["contour_id"])
    for key, ids in groups.items():
        if key[0] == "tap":
            L.process(part_id, {"name": "setHoleFeature", "contourIds": ids, "holeType": "HOLE_TYPE_TAP"})
            L.process(part_id, {"name": "setHoleProperty", "contourIds": ids, "propertyName": "holeThread",
                                "propertyValue": key[1]})
        else:
            L.process(part_id, {"name": "setHoleFeature", "contourIds": ids, "holeType": "HOLE_TYPE_COUNTERSINK"})
            for prop, val in (("countersinkOutsideDiameter", round(key[1] * units / IN, 3)), ("countersinkAngle", key[2]),
                              ("countersinkSide", key[3])):
                L.process(part_id, {"name": "setHoleProperty", "contourIds": ids, "propertyName": prop,
                                    "propertyValue": val})
    s2 = L.summary(part_id)
    got = {}
    for h in L.holes_of(s2):
        if h["hole_type"] != "HOLE_TYPE_STANDARD":
            k = (h["hole_type"], h.get("thread") or (h.get("countersink") or {}).get("side"))
            got[str(k)] = got.get(str(k), 0) + 1
    want = {}
    for key, ids in groups.items():
        k = ("HOLE_TYPE_TAP", key[1]) if key[0] == "tap" else ("HOLE_TYPE_COUNTERSINK", key[3])
        want[str(k)] = want.get(str(k), 0) + len(ids)
    out["features"] = dict(applied={" ".join(str(x) for x in k): len(v) for k, v in groups.items()},
                           check=dict(want=want, got=got, ok=want == got))
    if want != got:
        raise RuntimeError(f"{p['vid']}: features after processing {got}, wanted {want}")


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
        apply_feats(pr["part_id"], p, out)
        s = L.summary(pr["part_id"])
        out.update(material=s.get("material"), size=s.get("size"), part_type=s.get("part_type"),
                   n_bends=len(s.get("bends") or []), n_holes=len(L.holes_of(s)))
        out["quote"] = L.quote(c["order_guid"])
    except Exception as e:                           # stop this part at the first failure; keep what was read
        out["error"] = str(e)[:400]
        res["notes"].append(f"{p['vid']}: stopped: {str(e)[:200]}")
    try:
        out["dfm_check"] = OM.dfm_check(p["path"], p["mid"])
    except Exception as e:
        res["notes"].append(f"{p['vid']}: dfm_check: {str(e)[:200]}")
    res["parts"][p["vid"]] = out


def save(res):
    import re
    text = json.dumps(L.redact(res), indent=1, default=str)
    text = re.sub(r"\b[A-Z]-[0-9a-f]{8}(?:-[0-9a-f]{1,12})*", "<redacted id>", text)
    (OUT / "oshcut" / "oshcut_cube.json").write_text(text)


NOTES = {
    "MK-01c": "flat_a.f_mk01's recipe on the cube's deck: 9.525 +-0.43 thick (machined 10.0 +-0.05), so the "
              "X-LSM100B, the recoater, the well block and the plate sit 0.475 lower and the powder plane 0.475 under "
              "the focal plane (set at commissioning, or a 0.020 in. shim sheet under the deck); rolled plate, not "
              "faced: check its flatness against the 0.1 mm the stage and well block want; the 4 M6 deck screws are "
              "clearance holes as machined",
    "MK-08f": "flat_b.arm_flat at the cube's X-LSM100B: 6.35 thick (machined 8: z 27-33.35 above the powder plane, "
              "was 27-35), 44.2 long from the hopper's end wall to the bracket's upright; its M3 flat head (OSH Cut "
              "countersink) goes into the bent MK-08e's hand-tapped hole at rc_y - 18.825 (the machined arm's c'bore "
              "was at rc_y - 18.0, for the machined bracket)",
    "MK-12b": "flat_a.mk12_bent with the X-LSM100B's numbers: one bent solid 0.036 in. throughout (parts.py's top "
              "and skirt are two bodies), slot square-ended and 17 wide to rc_y - 7 (parts.py 14 wide to rc_y - 10), "
              "through the bend and 1 mm into the skirt, so the bent bracket's R11.2 (OSH Cut's inside radius for 1/4 "
              "in. 304) clears it; the foot's 3 x Ø3.4 as machined",
}


def rows_of(res, parts):
    opts = {r["option_id"]: r for r in read_csv(HERE / "options.csv")}
    fee = {k: num(opts[f"MP-order-oshcut-{k}"]["cost_exp_usd"], 0.0) for k in ("standard", "expedited", "priority-rush")}
    inv = {r["pid"]: r for r in read_csv(OUT / "inventory.csv")}
    rows = []
    for p in parts:
        o = res["parts"].get(p["vid"]) or {}
        q = o.get("quote") or {}
        i = inv[p["pid"]]
        dfm = o.get("dfm_check") or {}
        for lo_ in q.get("lead_options", []):
            key = lo_["name"].lower().replace(" ", "-")
            has_fee = key in fee
            line = lo_["total_usd"] - fee.get(key, 0.0)
            ship = d(lo_["ship_date"][:10])
            arrive = busday_add(ship, 1)               # Vineyard, Utah: ground, the next business day
            ex = cal_days(ORDER_DAY, arrive)
            hi = cal_days(ORDER_DAY, busday_add(arrive, SLIP_BD))
            sp, sn = safety(p["pid"], True)
            extra = {"route": "flat (laser-cut" + (", bent)" if p["bends"] else ")"), "fits_quoted": True, "setups": 0,
                     "flat_removed_volume": "0 cm3 (cut profile)", "bends_found": dfm.get("bend_count"),
                     "dfm_manufacturable": dfm.get("manufacturable"), "dfm_errors": len(o.get("dfm_errors") or []),
                     "dfm_warnings": [f["title"] for f in dfm.get("findings") or []],
                     "osh_features": (o.get("features") or {}).get("applied"),
                     "thickness": f"{p['info']['thickness_mm']} mm (drawn {p['info']['drawn_mm']})",
                     "byu_work": p["byu_work"], "flat_study_recipe": {"MK-01c": "flat_a.f_mk01", "MK-08f":
                                                                      "flat_b.arm_flat",
                                                                      "MK-12b": "flat_a.mk12_bent"}[p["pid"]]}
            rows.append(row(
                option_id=f"MP-{p['vid']}-oshcut-" + (f"flat-{key}" if has_fee else key),
                description=(f"{p['vid']}: " + {
                    "MK-01c": "the cube's deck laser-cut from 3/8 in. 6061-T6, M5 tapped and M3 countersunk by OSH "
                              "Cut, 11 M3 tapped by hand",
                    "MK-08f": "the cube's hopper arm laser-cut from 1/4 in. 6061-T6, M3 countersunk by OSH Cut, 2 M3 "
                              "tapped by hand in its end",
                    "MK-12b": "the cube's stage shield, 0.036 in. 304 #2B laser-cut and bent twice"}[p["pid"]]
                    + f", at OSH Cut, {lo_['name']}"),
                vendor="OSH Cut", part_numbers=p["pid"], qty=p["qty"], cost_low_usd=line, cost_exp_usd=line,
                cost_high_usd=line * 1.05, lead_days_low=ex, lead_days_exp=ex, lead_days_high=hi,
                byu_hours=round(p["byu_h"], 2), safety_pass=sp, safety_notes=sn,
                function_metrics=metrics(i, extra, ex), status="quote",
                source_url=("https://app.oshcut.com/api (public API, no account; the cart's link is left out because "
                            "it opens the cart for anyone); desktop-lpbf/pareto/outsourced-parts/out/oshcut/"
                            f"oshcut_cube.json; desktop-lpbf/pareto/outsourced-parts/out/flat/{p['file']}"),
                read_utc=o.get("read_utc", res["read_utc"]),
                notes=(f"one-part cart ${lo_['total_usd']:.2f}" + (f" less OSH Cut's order charge "
                       f"${fee[key]:.2f} (add MP-order-oshcut-{key} once per order)" if has_fee else
                       " with the order charge in it (no Standby order row)") +
                       f"; ships {lo_['ship_date'][:10]} ({lo_.get('business_days')} business days), in hand the "
                       f"next business day; prices valid until {str(q.get('prices_valid_until', '?'))[:16]} UTC; "
                       "shipping and Utah tax at checkout (not shown); " + NOTES[p["pid"]] + (
                           "; OSH Cut's DFM: " + ", ".join(f["title"] for f in dfm.get("findings") or [])
                           if dfm.get("findings") else ""))))
    return rows


def main(mode=""):
    (OUT / "oshcut").mkdir(exist_ok=True)
    parts = build()
    for p in parts:
        print(p["vid"], p["file"], json.dumps(p["info"], default=str)[:600])
    if mode == "build":
        return
    if mode == "rows":
        res = json.loads((OUT / "oshcut" / "oshcut_cube.json").read_text())
    else:
        res = dict(read_utc=dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), parts={}, notes=[])
        for p in parts:
            quote_part(p, res)
        res["log"] = L.LOG
        save(res)
    rows = rows_of(res, parts)
    write_csv(OUT / "oshcut_cube_options.csv", rows, COLS)
    for p in parts:
        o = res["parts"][p["vid"]]
        print(p["vid"], o.get("type"), "features", o.get("features"), "dfm", o.get("dfm_errors"), o.get("dfm_warnings"),
              [(x["name"], x["total_usd"], x["ship_date"]) for x in (o.get("quote") or {}).get("lead_options", [])],
              [f["title"] for f in (o.get("dfm_check") or {}).get("findings") or []], o.get("error", ""))
    print("notes:", res["notes"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
