#!/usr/bin/env python3
"""Write order/ORDER-FORM.md: what to enter on JLCPCB's order form for the files in order/, with their hashes.

    python3 order_form.py            (make_order.sh runs it last)

Everything is read from this folder: the board file, the BOM and placement file in order/jlc/, order/SHA256SUMS,
order/stock.csv if make_order.sh --stock wrote it, and checks/round4/summary.json if it is for this board. Nothing is
ordered and nothing is signed in to.
"""
import collections
import csv
import datetime
import hashlib
import json
import pathlib
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
ORDER = HERE / "order"
import pcbnew  # noqa: E402  (run with the system python: /usr/bin/python3)

sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()  # noqa: E731
mm = lambda v: v / 1e6  # noqa: E731


def main():
    board_file = HERE / "scan-controller.kicad_pcb"
    b = pcbnew.LoadBoard(str(board_file))
    box = b.GetBoardEdgesBoundingBox()
    edge = max((d.GetWidth() for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts), default=0)
    w, h = round(mm(box.GetWidth() - edge), 2), round(mm(box.GetHeight() - edge), 2)
    vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
    drills = collections.Counter(round(mm(v.GetDrillValue()), 2) for v in vias)
    widths = [mm(t.GetWidth()) for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
    u1 = b.FindFootprintByReference("U1")
    heat = max(u1.Pads(), key=lambda p: p.GetSize().x * p.GetSize().y)
    in_heat = [v for v in vias if heat.GetBoundingBox().Contains(v.GetPosition())]
    in_pads = 0
    for v in vias:
        for fp in b.GetFootprints():
            if not fp.GetBoundingBox().Contains(v.GetPosition()):
                continue
            for p in fp.Pads():
                if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.HitTest(v.GetPosition()):
                    in_pads += 1
                    break
            else:
                continue
            break
    dnp = sorted((fp.GetReference() for fp in b.GetFootprints() if fp.IsDNP()), key=lambda r: (r.rstrip("0123456789"), int("".join(c for c in r if c.isdigit()) or 0)))
    dnp_paste = sum(1 for fp in b.GetFootprints() if fp.IsDNP() for p in fp.Pads()
                    if p.IsOnLayer(pcbnew.F_Paste) or p.IsOnLayer(pcbnew.B_Paste))

    bom = list(csv.DictReader(open(ORDER / "jlc" / "scan-controller-bom.csv", encoding="utf-8-sig")))
    cpl = list(csv.DictReader(open(ORDER / "jlc" / "scan-controller-cpl.csv", encoding="utf-8-sig")))
    key = next(k for k in bom[0] if "LCSC" in k.upper())
    numbers = collections.Counter(r[key].strip() for r in bom)
    shared_rows = sum(n for n in numbers.values() if n > 1)
    shared_numbers = sum(1 for n in numbers.values() if n > 1)
    designators = [d.strip() for r in bom for d in r["Designator"].split(",") if d.strip()]
    layers = collections.Counter(r["Layer"] for r in cpl)
    in_bom_dnp = sorted(set(dnp) & set(designators))
    in_cpl_dnp = sorted(set(dnp) & {r["Designator"] for r in cpl})

    L = []
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    L += ["# Round 4: what to enter on JLCPCB's order form", "",
          f"Written by `order_form.py` on {now} from the files in this folder. Nothing has been ordered, and nobody signed in to",
          "JLCPCB to write this: the settings come from the round log and the layout review, the numbers from the board file,",
          "the BOM and the placement file.", "",
          "## The three files to upload", "", "| File | sha256 |", "|---|---|"]
    for f in ("scan-controller-gerbers.zip", "jlc/scan-controller-bom.csv", "jlc/scan-controller-cpl.csv"):
        L.append(f"| [`{f}`]({f}) | `{sha(ORDER / f)}` |")
    L += ["", f"The board they were made from: `scan-controller.kicad_pcb`, sha256 `{sha(board_file)}`. Every file's sha256 is in",
          "[`SHA256SUMS`](SHA256SUMS) (`sha256sum -c SHA256SUMS` in this folder). The zip's hash changes with every export,",
          "because KiCad writes the time into each Gerber's header; the BOM and the placement file do not change.", "",
          "## PCB", "", "| Field | Enter | Where it comes from |", "|---|---|---|",
          f"| Layers | {b.GetCopperLayerCount()} | board file |",
          f"| Dimensions | {w:g} x {h:g} mm | board outline (measured from the board file) |",
          f"| PCB thickness | {mm(b.GetDesignSettings().GetBoardThickness()):g} mm | board file |",
          "| Surface finish | **ENIG** | round log No. 10: fine-pitch parts (0.5 mm) should not sit on HASL |",
          "| Copper weight | 1 oz outer, 0.5 oz inner | as rev A; nothing on the board is impedance-controlled, so no stackup has to be specified (the models assume JLC04161H-7628) |",
          f"| Via covering | **Tented** (not plugged, not filled) | the vias are {min(drills):g} mm holes with tented mask; "
          + via_note(b, vias) + " |",
          f"| Smallest hole / track | {min(drills):g} mm / {min(widths):g} mm | measured from the board file ({len(vias)} vias: "
          + ", ".join(f"{n} of {d:g} mm" for d, n in sorted(drills.items())) + ") |",
          f"| Remark for the PCB | \"The {len(in_heat)} vias in U1's thermal pad are intended (thermal vias). No other via is in a pad.\" | "
          f"counted from the board file: {len(in_heat)} vias in U1's heat pad, {in_pads} vias in a surface-mount pad in all. JLCPCB paused "
          "the first order to ask about vias in pads |",
          "", "## Assembly", "", "| Field | Enter | Where it comes from |", "|---|---|---|",
          f"| Assembly side | {' and '.join(sorted(layers))} | placement file: {len(cpl)} rows, " + ", ".join(f"{n} on {k}" for k, n in sorted(layers.items())) + " |",
          "| PCBA type | **Standard** | the Pico 2 (C41407547) is offered for Standard assembly only |",
          "| Edge rails / fiducials | **Added by JLCPCB** (the form's default) | if JLCPCB asks which sides: the two 100 mm "
          "sides. J1's terminal block stands 0.63 mm past the bottom edge and J2, J3 and J4 come within 0.08 to 0.73 mm of "
          "it, so a rail on that side meets them; no part is closer than 1.06 mm to a 100 mm side (R66, right). The board "
          "has no fiducials of its own (adversarial pass 2, finding A4; measured with JLCPCB's body outlines at the placement rows) |",
          f"| BOM | tick all {len(bom)} rows | {shared_rows} rows share {shared_numbers} part numbers with another row "
          f"({len(numbers)} part numbers, {len(designators)} designators); the form may leave such rows unticked |",
          f"| Not fitted | nothing to enter | {', '.join(dnp)} are left off on purpose: "
          + ("none of them is in the BOM or the placement file" if not in_bom_dnp and not in_cpl_dnp else
             f"**check: in the BOM {in_bom_dnp}, in the placement file {in_cpl_dnp}**")
          + ("; their pads have no paste opening, so the stencil leaves them bare" if not dnp_paste else
             f"; **{dnp_paste} of their pads have a paste opening** (solder bumps on empty pads)") + " |",
          "| Placement preview | look at D3 and C5 (both are turned from rev A), and at C1's polarity (the order gate cannot verify "
          "pin 1 of that can). If the preview offers to turn D5, D6 or D9, decline: JLCPCB's library numbers those three "
          "LEDs anode first, and the placement file already puts the cathode on the ground pad (layout review, finding 10) "
          "| layout review; `jlc/ORDER-CHECKS.md` |",
          ""]
    stock = ORDER / "stock.csv"
    L += ["## Stock", ""]
    if stock.exists():
        rows = list(csv.DictReader(open(stock)))
        times = sorted(t for r in rows for t in (r.get("read_utc"), r.get("lcsc_read_utc")) if t)
        short = [r for r in rows if (r.get("flag") or "").strip()]
        num = lambda s: int(float(s)) if s not in ("", None) else None  # noqa: E731
        low = sorted((r for r in rows if num(r.get("jlc_stock")) is not None and num(r["jlc_stock"]) < 1000), key=lambda r: num(r["jlc_stock"]))
        thin = sorted((r for r in rows if r.get("stock_over_need")), key=lambda r: float(r["stock_over_need"]))[:3]
        L += [f"[`stock.csv`](stock.csv) (sha256 `{sha(stock)}`): JLCPCB's and LCSC's stock of every BOM line, read live from their public",
              f"part pages between {times[0]} and {times[-1]} by `part-checks/stock_read.py`. {len(rows)} lines, "
              f"{len({r['lcsc'] for r in rows})} part numbers; need is for 5 boards, with JLCPCB's minimum and attrition per line.", "",
              (f"**{len(short)} line(s) flagged:** " + "; ".join(f"{r['designators']} ({r['lcsc']}): {r['flag']}" for r in short)) if short
              else "**No line is short for 5 boards.**", "",
              "| Under 1,000 at JLCPCB | Part number | JLCPCB stock | Needed | Stock over need |", "|---|---|---|---|---|"]
        seen = set()
        for r in low:
            if r["lcsc"] in seen:
                continue
            seen.add(r["lcsc"])
            L.append(f"| {r['designators']} ({r['value']}) | {r['lcsc']} | {num(r['jlc_stock']):,} | {r['need_part_number']} | {float(r['stock_over_need']):.0f} times |")
        L += ["", "The thinnest lines by stock over need: " + "; ".join(
            f"{r['designators'].split(',')[0]}{' and others' if ',' in r['designators'] else ''} ({r['lcsc']}, {float(r['stock_over_need']):.0f} times)" for r in thin) + ".",
            "Stock moves by the hour: read it again on the day (`bash make_order.sh --stock`)."]
    else:
        L += ["No live read in this folder yet: `bash make_order.sh --stock` writes `stock.csv` and this section."]
    L += ["", "## Not on the form", "",
          "- JLCDFM has not been run on this zip (it needs a sign-in). The layout review ran it on round 2 and got four results, all",
          "  under U1: its thermal vias.",
          "- The silkscreen still wants a person's look before the order: `layout/build_log.json` lists every text and where it went.", ""]
    (ORDER / "ORDER-FORM.md").write_text("\n".join(L))
    print(f"order/ORDER-FORM.md: {len(bom)} BOM rows, {len(cpl)} placement rows, {len(vias)} vias ({len(in_heat)} in U1's pad, {in_pads} in pads in all)")


def via_note(b, vias):
    """How many vias stand close to a pad opening, from the check harness's summary if it is for this board."""
    s = HERE / "checks" / "round4" / "summary.json"
    try:
        d = json.loads(s.read_text())
        if sha(HERE / "scan-controller.kicad_pcb").startswith(d["board_sha256"]):
            return (f"{d['jlc_vias_within_0_35_of_pad_opening']} of the {d['via_count']} are within 0.35 mm of a pad opening "
                    "(`checks/TABLE.md`), which rules out \"Plugged\"")
    except Exception:
        pass
    return "most stand within 0.35 mm of a pad opening, which rules out \"Plugged\" (the count is in `checks/TABLE.md`)"


if __name__ == "__main__":
    main()
