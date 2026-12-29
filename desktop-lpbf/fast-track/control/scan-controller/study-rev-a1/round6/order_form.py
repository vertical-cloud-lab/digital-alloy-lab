#!/usr/bin/env python3
"""Write order/ORDER-FORM.md: what to enter on JLCPCB's order form for the files in order/, with their hashes.

    python3 order_form.py            (make_order.sh runs it last)

Everything is read from this folder: the board file, the BOM and placement file in order/jlc/, order/SHA256SUMS,
order/stock.csv if make_order.sh --stock wrote it, and checks/round6/summary.json if it is for this board. Nothing is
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
    # vias whose ring touches a surface-mount copper pad, and those touching one other than U1's heat pad
    # (adversarial passes 7 and 8: the ring, not only the center; copper pads only; the box grown by the ring)
    in_pads = other_pads = 0
    for v in vias:
        r = v.GetWidth(pcbnew.F_Cu) // 2
        hits = []
        for fp in b.GetFootprints():
            bb = fp.GetBoundingBox()
            bb.Inflate(r)
            if not bb.Contains(v.GetPosition()):
                continue
            hits += [(fp.GetReference(), p.GetNumber()) for p in fp.Pads()
                     if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.IsOnCopperLayer() and p.HitTest(v.GetPosition(), r)]
        if hits:
            in_pads += 1
            if any(h != ("U1", heat.GetNumber()) for h in hits):
                other_pads += 1
    dnp = sorted((fp.GetReference() for fp in b.GetFootprints() if fp.IsDNP()), key=lambda r: (r.rstrip("0123456789"), int("".join(c for c in r if c.isdigit()) or 0)))
    dnp_paste = sum(1 for fp in b.GetFootprints() if fp.IsDNP() for p in fp.Pads()
                    if p.IsOnLayer(pcbnew.F_Paste) or p.IsOnLayer(pcbnew.B_Paste))
    past = overhangs(b, box, edge)
    long_sides = "166 mm" if w >= h else "100 mm"
    short_sides = "100 mm" if w >= h else "166 mm"
    bottom = sorted(past.get("bottom", {}).items(), key=lambda kv: -kv[1].get("fab", 0))
    j2_past = past.get("bottom", {}).get("J2", {}).get("fab", 0)
    refs = sorted((r for r, _ in bottom), key=natural)
    rail_remark = (f"Edge rails on the left and right ({min(w, h):g} mm) edges only, none on the {max(w, h):g} mm edges: "
                   + (f"{refs[0]} to {refs[-1]}" if len(refs) > 2 else and_list(refs))
                   + " sit on the bottom edge" + (", and J2's shell stands about 4.6 mm past it" if j2_past else "")
                   + ".") if bottom else ""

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
    L += ["# Round 6: what to enter on JLCPCB's order form", "",
          f"Written by `order_form.py` on {now} from the files in this folder. Nothing has been ordered, and nobody signed in to",
          "JLCPCB to write this: the settings come from the round log and the layout review, the numbers from the board file,",
          "the BOM and the placement file.", "",
          "Round 6 is round 4's board with one chip changed at the laser gate (U20 is a UCC5304DWVR, C2878299), so this form is",
          "round 4's with round 6's files and counts. Every setting is the same. Where a row cites \"adversarial pass N\" or",
          "\"round 5\", those are round 4's passes and round 5's reviews in `../../ROUNDS.md`.", "",
          "## The three files to upload", "", "| File | sha256 |", "|---|---|"]
    for f in ("scan-controller-gerbers.zip", "jlc/scan-controller-bom.csv", "jlc/scan-controller-cpl.csv"):
        L.append(f"| [`{f}`]({f}) | `{sha(ORDER / f)}` |")
    L += ["", f"The board they were made from: `scan-controller.kicad_pcb`, sha256 `{sha(board_file)}`. The sha256 of every file but this form and",
          "`stock.csv` (whose hash is below) is in [`SHA256SUMS`](SHA256SUMS) (`sha256sum -c SHA256SUMS` in this folder). The zip's hash changes with every export,",
          "because KiCad writes the time into each Gerber's header; the BOM and the placement file do not change.", "",
          "## PCB", "", "| Field | Enter | Where it comes from |", "|---|---|---|",
          f"| Layers | {b.GetCopperLayerCount()} | board file |",
          f"| Dimensions | {w:g} x {h:g} mm | board outline (measured from the board file) |",
          f"| PCB thickness | {mm(b.GetDesignSettings().GetBoardThickness()):g} mm | board file |",
          "| Surface finish | **ENIG** | round log No. 10: fine-pitch parts (0.5 mm) should not sit on HASL |",
          "| Copper weight | 1 oz outer, 0.5 oz inner | as rev A; nothing on the board is impedance-controlled, so no stackup has to be specified (the models assume JLC04161H-7628) |",
          f"| Via covering | **Plugged**, with the via sentence in the remark below | the form turns \"Tented\" off for this board (\"upgraded to Via Plugged for free\"; same with ENIG and both HASL finishes, read live 17:09 UTC, Dec 25), and rev A was ordered and accepted as Plugged with vias closer to pads than these. JLCPCB's rule is that vias under 0.35 mm from a pad opening can't be ink-plugged, so the remark asks for mask only there. Copper-filled vias would add about $345. The vias are {min(drills):g} mm holes with tented mask; "
          + via_note(b, vias) + " |",
          f"| Smallest hole / track | {min(drills):g} mm / {min(widths):g} mm | measured from the board file ({len(vias)} vias: "
          + ", ".join(f"{n} of {d:g} mm" for d, n in sorted(drills.items())) + ") |",
          f"| Remark for the PCB | \"The {len(in_heat)} vias in U1's thermal pad are intended (thermal vias); leave them as drawn, no plugging or filling."
          + (" No other via is in a surface-mount pad." if other_pads == 0 else
             f" **CHECK: {other_pads} other via(s) touch a surface-mount pad; this remark is not true as written.**")
          + " Vias closer than 0.35 mm to a pad opening: cover them with solder mask only, do not plug them, and keep ink off the pads."
          + (f" {rail_remark}" if rail_remark else "") + "\" | "
          f"counted from the board file: {len(in_heat)} vias in U1's heat pad, {in_pads} vias in a surface-mount pad in all. JLCPCB paused "
          "the first order to ask about vias in pads. The rail sentence is from the edge-rail row below (adversarial pass 3, finding C1); "
          "if the form also has an assembly remark, put it there too |",
          "", "## Assembly", "", "| Field | Enter | Where it comes from |", "|---|---|---|",
          f"| Assembly side | {' and '.join(sorted(layers))} | placement file: {len(cpl)} rows, " + ", ".join(f"{n} on {k}" for k, n in sorted(layers.items())) + " |",
          "| PCBA type | **Standard** | the Pico 2 (C41407547) is offered for Standard assembly only, with X-ray inspection: JLCPCB may add its fee for that |",
          f"| Edge rails / fiducials | **Added by JLCPCB, on the two {min(w, h):g} mm sides only**: say so in the remark (above) | "
          + rail_note(past, w, h) + " The form's own setting puts the rails on the wrong sides: it changes the size to 166 x 110 mm, which is 5 mm on each 166 mm side (read live, Dec 25), so check the rail sides in the production file. The board has no fiducials of its own (adversarial passes 2 and 3, findings A4 and C1) |",
          f"| BOM | tick all {len(bom)} rows | {shared_rows} rows share {shared_numbers} part numbers with another row "
          f"({len(numbers)} part numbers, {len(designators)} designators); the form may leave such rows unticked |",
          f"| Not fitted | nothing to enter | {', '.join(dnp)} are left off on purpose: "
          + ("none of them is in the BOM or the placement file" if not in_bom_dnp and not in_cpl_dnp else
             f"**check: in the BOM {in_bom_dnp}, in the placement file {in_cpl_dnp}**")
          + ("; their pads have no paste opening, so the stencil leaves them bare" if not dnp_paste else
             f"; **{dnp_paste} of their pads have a paste opening** (solder bumps on empty pads)") + " |",
          "| Confirm Parts Placement / Confirm Production file | **Yes** / **Yes** | so that the placement (D3, C5, C1, below) and the "
          "production files can be checked before the build (round 5's board review, C-4); JLCPCB confirms by itself after 48 h (production file) and 72 h (placement) unless \"Do not confirm automatically\" is ticked |",
          "| Mark on PCB (JLCPCB's order number) | your choice: \"Remove Mark\" (a small fee), or JLCPCB's own place | the board has no "
          "`JLCJLCJLCJLC` text, so \"Specify position\" is not available (round 5's board review, C-4) |",
          "| Quantity | your choice | stock is read for 5 boards (below) |",
          "| Everything else | the form's defaults | FR-4, green mask, white silkscreen, 1 design, single pieces, no impedance control, no castellated holes, no edge plating |",
          "| Placement preview | look at D3 and C5 (both are turned from rev A), and at C1's polarity (the order gate cannot verify "
          "pin 1 of that can). Look at U20, the one footprint new in round 6: its pin 1 (IN) is at the top right of the part, "
          "beside the printed triangle, with JLCPCB's footprint turned 180° (round 6's pass 1, L7). If the preview offers to turn D5, D6 or D9, decline: JLCPCB's library numbers those three "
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
            "Stock moves by the hour: read it again on the day, from `round6/`, with",
            "`python3 part-checks/stock_read.py order/jlc/scan-controller-bom.csv /tmp/stock.csv --pages`. That touches no upload file;",
            "`make_order.sh` would export the zip again, with a new hash (adversarial pass 6). The reader exits with 0 when every line is in stock;",
            "2 when a line is short, unread or cannot be bought; and 3 when the site answers HTTP 403 twice: start the lab's tunnel and add",
            "`--proxy 127.0.0.1:1080`. Add `--boards N` for a quantity other than 5, and read its last line (\"N lines flagged, M of them",
            "stop an order\"), since a bad argument also exits with 2 (adversarial passes 7 and 8)."]
    else:
        L += ["No live read in this folder yet: `bash make_order.sh --stock` writes `stock.csv` and this section."]
    L += ["", "## Not on the form", "",
          "- **JLCDFM has not seen round 6's files:** it needs a sign-in, and round 6 was built without one. Run its board check and its",
          "  assembly check on this zip, BOM and placement file on the day, and look at U20 in the placement preview: it is the one",
          "  footprint JLCDFM has not seen on this board (a wide SOIC-8; `out/jlc_footprint_check/` fits JLCPCB's own footprint to",
          "  the pads, pin 1 on pad 1). JLCDFM ran twice on round 4 (Dec 25; checks only, nothing ordered), where all 85 BOM lines",
          "  matched. The red results to expect, from those runs:",
          "  \"Lead to hole distance\" at U1's four thermal vias; connectors at the board edge; the Pico's edge pads; and J1's leads read",
          "  as 0.56 mm too short, a false alarm (JLCPCB's 3D model for J1 is of another part; the maker's drawing gives 4.10 mm pins",
          "  through a 1.6 mm board). See `../../ROUNDS.md`, \"Order files\".",
          "- The rails come attached. Take them off before the first USB connection, since the right one blocks the Pico's USB plug.",
          "  Never clamp the top side at the right edge: the Pico's USB receptacle sits on the break line. Lay the board top side up",
          "  with the break line on a bench edge (the underside is bare there), hold it down by hand away from the Pico, and press the",
          "  rail down. Then look at R66 (0.99 mm from the edge), C8 (1.38 mm, in the buck's ripple-injection network) and the Pico's",
          "  edge pads, and check continuity from C8 pad 2 to R1 pad 2 (C8 reaches the feedback node through a via 0.95 mm from the",
          "  edge). JLCPCB also offers to remove the rails, for a fee (adversarial passes 4 and 5).",
          "- The silkscreen still wants a person's look before the order: `out/silkscreen_top.png` draws the top side as JLCPCB would",
          "  print it. Round 6 keeps round 4's texts and prints five references again (U20, D5, C81, C82, R39);",
          "  `layout/build_log.json` says where each went.", ""]
    (ORDER / "ORDER-FORM.md").write_text("\n".join(L))
    print(f"order/ORDER-FORM.md: {len(bom)} BOM rows, {len(cpl)} placement rows, {len(vias)} vias ({len(in_heat)} in U1's pad, {in_pads} in pads in all)")


def overhangs(b, box, edge):
    """How far each fitted part's fab and courtyard outlines stand past each side of the board outline, in mm
    (adversarial pass 3, finding C1: JLCPCB's 3D-model outlines cover only part of J2, so they are not used here)."""
    x0, y0 = mm(box.GetX() + edge / 2), mm(box.GetY() + edge / 2)
    x1, y1 = mm(box.GetRight() - edge / 2), mm(box.GetBottom() - edge / 2)
    out = collections.defaultdict(dict)
    for fp in b.GetFootprints():
        if fp.IsDNP():
            continue
        for name, layer in (("fab", pcbnew.F_Fab), ("courtyard", pcbnew.F_CrtYd)):
            shapes = [g for g in fp.GraphicalItems() if g.GetLayer() == layer and isinstance(g, pcbnew.PCB_SHAPE)]
            if not shapes:
                continue
            bb = shapes[0].GetBoundingBox()
            for g in shapes[1:]:
                bb.Merge(g.GetBoundingBox())
            for side, d in (("left", x0 - mm(bb.GetX())), ("top", y0 - mm(bb.GetY())),
                            ("right", mm(bb.GetRight()) - x1), ("bottom", mm(bb.GetBottom()) - y1)):
                if d > 0.005:
                    out[side].setdefault(fp.GetReference(), {})[name] = round(d, 2)
    return out


def natural(ref):
    return (ref.rstrip("0123456789"), int("".join(c for c in ref if c.isdigit()) or 0))


def and_list(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def rail_note(past, w, h):
    """The edge-rail row's reasons, from overhangs()."""
    def parts(side):
        rows = sorted(past.get(side, {}).items(), key=lambda kv: -kv[1].get("fab", kv[1].get("courtyard", 0)))
        return ", ".join(f"{r} {v.get('fab', 0):.2f} / {v.get('courtyard', 0):.2f} mm" for r, v in rows)
    long_, short_ = max(w, h), min(w, h)
    t = []
    if past.get("bottom"):
        t.append(f"Fitted parts stand past the lower {long_:g} mm edge (fab outline / courtyard): {parts('bottom')}. "
                 "J2's is the D-sub's shell: the part JLCPCB fits stands 4.62 mm past by JLCPCB's own body outline (about 4.7 mm "
                 "by Connfly's drawing, round 5's board review, C-1; KiCad's outline is drawn for another D-sub), and J1's terminal block stands "
                 "1.16 mm past by JLCPCB's body outline (adversarial pass 3). "
                 "A rail on that side would sit under them.")
    t.append(f"Past the upper {long_:g} mm edge: " + (parts("top") if past.get("top") else "nothing") + ".")
    sides = [f"the {s} one, {parts(s)}" for s in ("left", "right") if past.get(s)]
    t.append(f"Past the {short_:g} mm sides: " + ("; ".join(sides) if sides else "nothing")
             + (" (the Pico's USB receptacle, on the module about 1 mm above a rail)" if "A1" in past.get("right", {}) or "A1" in past.get("left", {}) else "")
             + ".")
    return " ".join(t)


def via_note(b, vias):
    """How many vias stand close to a pad opening, from the check harness's summary if it is for this board."""
    s = HERE / "checks" / "round6" / "summary.json"
    try:
        d = json.loads(s.read_text())
        if sha(HERE / "scan-controller.kicad_pcb").startswith(d["board_sha256"]):
            return (f"{d['jlc_vias_within_0_35_of_pad_opening']} of the {d['via_count']} are within 0.35 mm of a pad opening "
                    "(`checks/TABLE.md`)")
    except Exception:
        pass
    return "most stand within 0.35 mm of a pad opening (the count is in `checks/TABLE.md`)"


if __name__ == "__main__":
    main()
