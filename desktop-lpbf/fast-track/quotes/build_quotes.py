"""Add the browser reads of the "real quotes" request (#294, 2026-12-11) to quotes/quotes.csv.

The flat-parts request started quotes.csv: OSH Cut through its public API, and SendCutSend's sheet and CNC
configurators (README, first half). This script appends the rows read in a headed browser on the lab network from
quotes/raw/:
- OSH Cut carts and SendCutSend prices for the current design (fab's 7 sheet parts and 17 laser-cut blanks of its
  plate parts) and for the flat layers as DXF;
- JLCCNC for 19 machined pieces;
- the sites that stopped at an account;
- the printed-parts request's cheapest and fastest offer per part and material (printed/quotes/summary.csv).

It keeps the flat request's columns, which flat/plan_flat.py reads, and fills in three more on every row:
- `version`:
  - flat: a flat request layer (flat/out);
  - flat (current design): one of fab's sheet parts;
  - machined (laser-cut blank): a blank from quotes/blanks.py, outline and through holes only;
  - machined: a STEP of the finished piece;
  - machined (as first designed): the flat request's SendCutSend CNC rows for pieces it later made flat;
  - printed;
  - gated: no price without an account.
- `dfm_notes`: the site's design-check findings and blocks. On the flat request's rows they are copied from `note`.
- `file`: the file uploaded.

Re-running replaces only this script's own rows, found by `source`.

    python desktop-lpbf/fast-track/quotes/build_quotes.py
"""
import csv
import json
import pathlib
import re

Q = pathlib.Path(__file__).resolve().parent
RAW = Q / "raw"
FT = Q.parent
OUT = Q / "quotes.csv"
PI, RUNNER = "browser on the lab Pi", "browser on the runner, through the lab Pi"
PRINTED = "printed-parts request (printed/quotes/)"
MINE = {PI, RUNNER, PRINTED}
SHOTS = "screenshots/browser"


def merged_cols(base):
    cols = list(base)
    for new, after in [("version", "part"), ("dfm_notes", "includes"), ("file", None)]:
        if new not in cols:
            cols.insert(cols.index(after) + 1 if after in cols else len(cols), new)
    return cols


old = list(csv.DictReader(OUT.open())) if OUT.exists() else []
COLS = merged_cols(list(old[0].keys()) if old else
                   ["part", "parent", "site", "process", "material", "thickness_in", "qty", "price_usd", "unit_usd",
                    "lead_time", "ship_or_delivery_date", "option", "shipping_usd", "includes", "date_read_utc",
                    "source", "screenshot", "note"])
DFM_WORDS = ("DFM", "not priced", "Unavailable", "manufacturable", "flange", "error", "warning", "email required")

theirs = []
for r in old:
    if r.get("source") in MINE:
        continue
    if not r.get("version"):
        p = r.get("process", "")
        r["version"] = ("machined (as first designed)" if p == "CNC machining (SendCutSend)" else
                        "machined" if "CNC" in p else "flat")
    if not r.get("dfm_notes"):
        r["dfm_notes"] = " | ".join(s.strip() for s in r.get("note", "").split(" | ")
                                    if any(w in s for w in DFM_WORDS))
    theirs.append(r)

rows = []


def add(**k):
    rows.append({c: k.get(c, "") for c in COLS})


def money(s):
    return float(str(s).replace("$", "").replace(",", ""))


def pid_of(name):
    return re.match(r"(MK-\d+[a-z]?)", name.replace("_", "-")).group(1)


def src(t):
    return PI if t < "2026-12-11T04:00" else RUNNER


def iso(text, kind):
    m = re.search(r"(Dec|Jan)\s+(\d+)", text or "")
    if not m:
        return ""
    mon = {"Dec": 12, "Jan": 1}[m.group(1)]
    return f"{2026 if mon == 12 else 2027}-{mon:02d}-{int(m.group(2)):02d} ({kind})"


def thk(material):
    m = re.search(r"([\d.]+)\"", material) or re.search(r"([\d.]+) in", material)
    return m.group(1) if m else ""


# ---- OSH Cut: one browser cart per run; prices depend on the cart ---------------------------------------------------
OSH_DFM = {"error": "OSH Cut design check: error (holes too small to cut in this thickness, or narrow features); "
                    "won't check out until fixed: leave the small holes out and drill them after",
           "warning": "OSH Cut design check: warning (small holes or narrow features)"}
FT1_QTY = {"MK-09e": 3, "MK-19": 3, "MK-26": 4, "MK-18b": 2}


def osh_dfm(s):
    if "error" in s:
        return OSH_DFM["error"]
    if "warning" in s:
        n = re.search(r"(\d+) warning", s)
        return OSH_DFM["warning"] + (f", {n.group(1)}" if n else "")
    return "passed"


flat_map = {}
for f in ["flat/out/flat_a.json", "flat/out/flat_b.json"]:
    dd = json.loads((FT / f).read_text())
    items = dd["pieces"].items() if isinstance(dd["pieces"], dict) else [(p["pid"], p) for p in dd["pieces"]]
    for _, p in items:
        for lay in p.get("layers") or []:
            flat_map[pathlib.Path(lay["dxf"]).name] = lay


def osh(raw, design, qty_of, label, includes, shots=""):
    d = json.loads((RAW / raw).read_text())
    for opt, blk in d.items():
        lead = re.search(re.escape(opt) + r"\n(\$[\d,.]+)\n([^\n]+)", blk["lead"])
        lt = lead.group(2) if lead else ""
        t = blk["read"]
        n = 0
        for fn, r in sorted(blk["rows"].items()):
            if not r["prices"]:
                continue
            q = qty_of(fn)
            n += q
            stem = fn.rsplit(".", 1)[0]
            if design == "flat":
                part, v = stem.replace("_", "-"), "flat"
            else:
                part = pid_of(stem)
                v = "machined (laser-cut blank)" if "_blank" in stem else "flat (current design)"
            unit = money(r["prices"][0])
            total = money(r["prices"][-1]) if len(r["prices"]) > 1 else unit * q
            add(part=part, version=v, parent=pid_of(stem), site="OSH Cut",
                process="laser cut" + (" (blank; machined after)" if "blank" in v else ""), material=r["material"],
                thickness_in=thk(r["material"]), qty=q, price_usd=f"{total:.2f}", unit_usd=f"{unit:.2f}",
                lead_time=lt, ship_or_delivery_date=iso(lt, "ships"), option=opt, includes=includes,
                dfm_notes=osh_dfm(r["dfm"]), date_read_utc=t, source=src(t), screenshot=shots,
                note=f"{label}; price in this cart (OSH Cut prices a cart as a whole)", file=fn)
        if lead:
            add(part=label, version="flat" if design == "flat" else "flat (current design) + machined (laser-cut blank)",
                site="OSH Cut", process="laser cut, one cart", qty=n, price_usd=f"{money(lead.group(1)):.2f}",
                lead_time=lt, ship_or_delivery_date=iso(lt, "ships"), option=opt, includes=includes,
                date_read_utc=t, source=src(t), screenshot=shots,
                note=f"cart subtotal for {len(blk['rows'])} files, {n} pieces, before tax and shipping", file=raw)


CUT_ONLY = "cut only: bends, taps and countersinks not added"
osh("oshcut_current_q1.json", "current", lambda fn: 1, "Current design, 24 files, 1 each", CUT_ONLY,
    f"{SHOTS}/oshcut_q1_standard_1.png to _4.png")
osh("oshcut_current_q2.json", "current", lambda fn: 2, "Current design, 24 files, 2 each", CUT_ONLY)
osh("oshcut_current_set.json", "current", lambda fn: FT1_QTY.get(pid_of(fn), 1),
    "Current design, 24 files, FT-1's quantities", CUT_ONLY, f"{SHOTS}/oshcut_set_standard_1.png to _4.png")
osh("oshcut_flat_set.json", "flat", lambda fn: flat_map[fn]["qty"] if fn in flat_map else 1,
    "Flat layers as DXF, 45 files, the flat request's quantities",
    CUT_ONLY + " (a DXF carries no bends: OSH Cut's errors on MK-08e, MK-12, MK-17b and MK-28e are bent layers)",
    f"{SHOTS}/oshcut_flat_set_standard_1.png to _7.png")
osh("oshcut_flat_q2.json", "flat", lambda fn: 2, "Flat layers as DXF, 45 files, 2 each", CUT_ONLY)

# ---- SendCutSend: price each at qty 1, 2 and 10, and "arrives as soon as" ------------------------------------------
SCS_INC = "cut only: bending, tapping and countersinking are greyed out for a DXF upload"
SCS_GATE = ("its shipping methods (standard against expedited) appear only after a name, phone, e-mail and address, "
            "which were not entered")
for raw, design in [("sendcutsend_current.json", "current"), ("sendcutsend_flat.json", "flat")]:
    d = json.loads((RAW / raw).read_text())
    for key, r in sorted(d.items()):
        if not r.get("q1"):
            continue
        blank = "_blank" in r["file"]
        v = "flat" if design == "flat" else ("machined (laser-cut blank)" if blank else "flat (current design)")
        extra = []
        if key in ("MK-08c-2", "MK-28c-2"):
            extra.append("SendCutSend has no 0.090 in. 6061 (the flat request's pick): priced at 0.100 in.")
        if key == "MK-12" and design == "current":
            extra.append("SendCutSend's 304 has no 0.036 in.: priced at 0.048 in.")
        shot = Q / SHOTS / f"sendcutsend_{key}.png"
        for q, k in [(1, "q1"), (2, "q2"), (10, "q10")]:
            if r.get(k):
                unit = money(r[k])
                add(part=key if design == "flat" else pid_of(key), version=v, parent=pid_of(key), site="SendCutSend",
                    process="laser cut" + (" (blank; machined after)" if blank else ""),
                    material=f"{r['material']} {r['thk']} in.", thickness_in=r["thk"], qty=q,
                    price_usd=f"{unit * q:.2f}", unit_usd=f"{unit:.2f}", lead_time='as stated: "Arrives as soon as"',
                    ship_or_delivery_date=iso(r["arrives"], f"arrives as soon as {r['arrives']}"),
                    option="configurator price; production and shipping options only at checkout", includes=SCS_INC,
                    dfm_notes="; ".join(extra + (r.get("warnings") or [])), date_read_utc=r["read"],
                    source=src(r["read"]), screenshot=f"{SHOTS}/{shot.name}" if shot.exists() else "",
                    note=SCS_GATE, file=r["file"])

# ---- JLCCNC: per-piece prices at the Standard build; the cart's three builds and its UPS ---------------------------
JNOTE = ("JLCCNC's defaults; 'quotation will be completed in 2-4 hours' (a person reviews it); made in China, shipped "
         "UPS Express Saver DDP")
JSHOT = {"jlccnc_batch1_q1.json": "jlccnc_10parts_default_finish.png", "jlccnc_batch1_q2.json": "jlccnc_10parts_qty2.png",
         "jlccnc_batch2_q1.json": "jlccnc_batch2_default.png"}
for raw, q, label, origin in [
        ("jlccnc_batch1_q1.json", 1, "JLCCNC batch 1, 10 pieces, 1 each", "fab's finished solid"),
        ("jlccnc_batch1_q2.json", 2, "JLCCNC batch 1, 10 pieces, 2 each", "fab's finished solid"),
        ("jlccnc_batch2_q1.json", 1, "JLCCNC batch 2, 9 pieces, 1 each", "the flat request's flat/out/step-machined")]:
    d = json.loads((RAW / raw).read_text())
    build = {b[0]: (b[1], b[2]) for b in d["build"]}
    ship = d["ship"][0] if d["ship"] else None
    t = d["read"]
    for it in d["items"]:
        if len(it) == 6:
            dims, pid, mat, fin, tol, price = it
        else:  # the qty-2 read kept only the piece and its line price
            (pid, price), dims = it, ""
            mat, fin, tol = "Aluminum 6061", "Bead blasting + Anodizing-Natural-Matte", "ISO 2768 medium"
        extra = []
        if pid == "MK-27b":
            extra.append("priced in 6061 by default; the part is 2 mm PEEK (the material wasn't changed)")
        if pid == "MK-06a":
            extra.append("priced in 6061 by default; the part is 304 seamless tube (the material wasn't changed)")
        if pid == "MK-24":
            extra.append("the 112.2 x 51.2 R5 bore 40 deep is wire EDM; the instant price is unlikely to include it")
        line = money(price)
        add(part=pid, version="machined", parent=pid, site="JLCCNC", process="CNC machining (JLCCNC)", material=mat,
            qty=q, price_usd=f"{line:.2f}", unit_usd=f"{line / q:.2f}",
            lead_time=f"build {build['Standard'][0]} days + UPS 2-4 business days", option="Standard build",
            includes=f"{fin}; {tol.split('  ')[0]}", dfm_notes="; ".join(extra), date_read_utc=t, source=src(t),
            screenshot=f"{SHOTS}/{JSHOT[raw]}", note=JNOTE + (f"; size {dims}" if dims else ""), file=f"{pid}.step ({origin})")
    for opt, (days, tot) in build.items():
        add(part=label, version="machined", site="JLCCNC", process="CNC machining (JLCCNC), one quote",
            qty=len(d["items"]) * q, price_usd=f"{money(tot):.2f}",
            lead_time=f"build {days} days + UPS 2-4 business days", option=f"{opt} build",
            shipping_usd=ship[0] if ship else "", includes="Bead blasting + Anodizing-Natural-Matte; ISO 2768 medium",
            date_read_utc=t, source=src(t), screenshot=f"{SHOTS}/{JSHOT[raw]}",
            note=JNOTE + (f"; shipping ${ship[0]} ({ship[1]}, {ship[2]})" if ship else ""), file=raw)
add(part="MK-10a", version="machined", parent="MK-10a", site="JLCCNC", process="CNC machining (JLCCNC)", qty=1,
    option="not priced", dfm_notes="not priced: the tube's STEP (two halves) didn't appear in the list after upload",
    date_read_utc="2026-12-11T04:37:00Z", source=RUNNER, file="MK-10a.step (flat/out/step-machined)")

# ---- sites that stopped before a price ------------------------------------------------------------------------------
GATES = [("Xometry", "CNC, wire EDM, sheet, printing", "after the upload, 'Enter Your Email' (a business e-mail) before "
          "any price; nothing entered", "2026-12-11T04:15:00Z", "xometry_email_gate.png"),
         ("Protolabs", "CNC, printing", "the quoting app redirects to Protolabs' sign-in page", "2026-12-11T04:27:00Z",
          "protolabs_gate.png"),
         ("Fictiv", "CNC", "the quoting app redirects to a log-in page", "2026-12-11T04:28:00Z", "fictiv_gate.png")]
for site, proc, why, t, shot in GATES:
    add(part="(all)", version="gated", site=site, process=proc, option="waiting on an account",
        dfm_notes=f"stopped before a price: {why}", date_read_utc=t, source=src(t), screenshot=f"{SHOTS}/{shot}")

# ---- printed: the printed-parts request's offers, summarized (not re-read) ------------------------------------------
pq = FT / "printed" / "quotes" / "summary.csv"
if pq.exists():
    for r in csv.DictReader(pq.open()):
        for which in ("cheapest", "fastest"):
            usd = r[f"{which}_usd"]
            if not usd:
                continue
            frm, by = r[f"{which}_from"], r[f"{which}_arrives_by"]
            add(part=r["part"], version="printed", parent=pid_of(r["part"]), site={"craftcloud": "Craftcloud", "jlc3dp": "JLC3DP"}.get(frm.split(":")[0], frm.split(":")[0]),
                process="3D printing", material=r["material_class"], qty=1, price_usd=f"{money(usd):.2f}",
                unit_usd=f"{money(usd):.2f}", lead_time=f"arrives by {by}",
                ship_or_delivery_date=f"{by[:10]} (arrives by)" if by[:2] == "20" else "",
                option=f"{which} of {r['offers']} offers: {frm}", includes="part and shipping",
                date_read_utc="2026-12-11", source=PRINTED, note="read by the printed-parts request; not re-read",
                file="printed/quotes/summary.csv")

with OUT.open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(theirs + rows)
print(f"{len(theirs)} rows kept, {len(rows)} added -> {OUT}")
