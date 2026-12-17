"""JLCPCB's price for 5 assembled scan controller boards, built from live reads (issue 551).

JLC's own assembled total needs a sign-in (the BOM/CPL step of its quote flow), so this script adds up the pieces
that were read live without one:

- the bare board: the quote page's own price for 5 pcs (out/jlc_live.json, read 2026-12-17);
- the parts: JLC's parts API, unit price at the order quantity with JLC's attrition and minimums
  (out/jlc_parts.json, read 2026-12-17);
- the assembly fees: JLC's public PCBA price page (out/jlc_live.json "pcba_fees");
- shipping: the quote page's own freight call at the assembled order's weight (estimate of the weight);
- the US tariff JLC pre-collects on DDP shipments (its public page: 35 % of the PCB and SMT value).

    python3 jlc_assembled.py      # writes out/jlc_assembled.json and prints the table

Every line carries its source. The result is an estimate built from live numbers, not JLC's checkout total.
"""
from __future__ import annotations

import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
BOARDS = 5


def main():
    live = json.loads((OUT / "jlc_live.json").read_text())
    parts = json.loads((OUT / "jlc_parts.json").read_text())
    fees_std = live["pcba_fees"]["standard"]
    fees_eco = live["pcba_fees"]["economic"]

    smd_joints = tht_joints = 0
    smt_unique, ext_smt_unique, xray_parts, std_only = set(), set(), [], []
    for ln in parts["lines"]:
        q = ln["qty_per_board"]
        pp = ln.get("pads_per_part", {})
        smd_joints += q * pp.get("smd", 0)
        tht_joints += q * pp.get("tht", 0)
        if ln.get("assembly_type") == "SMT Assembly":
            smt_unique.add(ln["lcsc"])
            if ln["basic_or_extended"] == "extended":
                ext_smt_unique.add(ln["lcsc"])
        if ln.get("xray_required"):
            xray_parts.append((ln["refs"], ln["value"], q))
        if str(ln.get("pcba_type", "")).startswith("Standard"):
            std_only.append((ln["refs"], ln["value"]))
    parts_usd = parts["meta"]["parts_usd_for_boards"]

    bare = live["bare"]["lead_free_hasl"]["stackup_JLC04161H-7628_no_impedance_tolerance"]
    pcb_usd = bare["total_usd_web_price"]

    # The Pico 2 module (C41407547) is "Standard only" and needs X-ray, so the order is Standard PCBA.
    xray_qty = sum(q for _, _, q in xray_parts) * BOARDS
    xray_rate = 1.64 if xray_qty <= 10 else 0.82  # JLC's tier: 1-10 pcs $1.64/pc, 11-50 pcs $0.82/pc
    area_cm2 = 16.6 * 10.0
    rows = [
        ("PCB, 5 pcs, 4 layers, LF-HASL, JLC04161H-7628 stackup (no impedance tolerance)", pcb_usd,
         "quoted live: JLC quote page, " + bare.get("read_utc", "2026-12-17")),
        ("Parts for 5 boards (76 LCSC numbers, JLC attrition and minimums)", parts_usd,
         "quoted live: JLC parts API, " + parts["meta"]["read_utc"]),
        ("Standard PCBA setup, single side", fees_std["setup_fee_usd"]["single_side"], "JLC price page (public)"),
        ("Stencil, single side", fees_std["stencil_usd"]["single_side"], "JLC price page (public)"),
        (f"SMT joints: {smd_joints} per board x {BOARDS}", round(smd_joints * BOARDS * 0.0016, 2),
         "JLC price page: $0.0016/joint (1-50,000)"),
        (f"Through-hole joints: {tht_joints} per board x {BOARDS}", round(tht_joints * BOARDS * 0.0164, 2),
         "JLC price page: $0.0164/joint (1-10,000)"),
        ("Hand-soldering labor, per order", fees_std["hand_soldering_labor_per_order_usd"], "JLC price page"),
        (f"Feeder loading: {len(smt_unique)} unique SMT parts x $1.53", round(len(smt_unique) * 1.53, 2),
         "JLC price page: Standard PCBA loads every basic and extended part"),
        (f"X-ray inspection: {xray_qty} Pico 2 modules", round(xray_qty * xray_rate, 2),
         f"JLC price page: ${xray_rate}/pc"),
        ("Packing", round(0.50 + 0.00003 * area_cm2 * BOARDS, 2), "JLC price page: $0.50 + $0.00003 x area (cm2)"),
    ]
    subtotal = round(sum(r[1] for r in rows), 2)
    weight_kg = 0.9  # estimate: 5 boards (~0.08 kg each assembled, the DB-25 and terminal blocks) plus packing
    ship = 29.57  # quoted live: UPS Express Saver (DDP) at 0.55-1.0 kg (out/jlc_live.json shipping_weight_grid)
    tariff = round(0.35 * subtotal, 2)
    total = round(subtotal + ship + tariff, 2)

    # The economic alternative: hand-solder the Pico 2 (left off JLC's BOM), the rest Economic PCBA.
    eco_rows = [
        ("PCB", pcb_usd), ("Parts without the Pico 2", round(parts_usd - _line_usd(parts, "A1"), 2)),
        ("Economic setup", fees_eco["setup_fee_usd"]), ("Stencil", fees_eco["stencil_usd"]),
        ("SMT joints", round((smd_joints - _pads(parts, "A1")) * BOARDS * 0.0016, 2)),
        ("Through-hole joints", round(tht_joints * BOARDS * 0.0164, 2)),
        ("Hand-soldering labor", fees_eco["hand_soldering_labor_per_order_usd"]),
        (f"Extended-part feeder loading: {len(ext_smt_unique) - 1} x $3.07",
         round((len(ext_smt_unique) - 1) * fees_eco["feeder_loading_per_unique_extended_part_usd"], 2)),
    ]
    eco_sub = round(sum(r[1] for r in eco_rows), 2)

    res = dict(
        what="JLCPCB price for 5 assembled scan controller boards: an estimate built from live reads (issue 551)",
        label="estimate from live reads: the bare board and the parts were quoted live; the assembly fees are "
              "JLC's posted prices; JLC's own checkout total needs a sign-in (its BOM/CPL step), so it wasn't read",
        boards=BOARDS,
        bare_5_usd=pcb_usd,
        bare_5_label="quoted live (JLC quote page)",
        bare_5_landed_usd=round(pcb_usd + 24.82 + 0.35 * pcb_usd, 2),
        bare_5_landed_note="+ UPS Express Saver (DDP) $24.82 at 0.41 kg (quoted live) + 35 % tariff (JLC's page)",
        standard_pcba_rows=[dict(item=a, usd=b, source=c) for a, b, c in rows],
        standard_pcba_subtotal_usd=subtotal,
        shipping_usd=ship, shipping_note=f"UPS Express Saver (DDP), quoted live for 0.55-1.0 kg; weight {weight_kg} kg "
                                         "is an estimate",
        tariff_usd=tariff, tariff_note="JLC pre-collects 35 % of the PCB and SMT value on DDP shipments (its public page)",
        assembled_5_total_usd=total,
        assembled_5_per_board_usd=round(total / BOARDS, 2),
        why_standard="The Pico 2 module (C41407547) is 'Standard only' at JLC and needs X-ray inspection",
        economic_alternative=dict(rows=[dict(item=a, usd=b) for a, b in eco_rows], subtotal_usd=eco_sub,
                                  note="Pico 2 left off JLC's BOM and soldered by hand at BYU (5 x ~$5-7 modules, "
                                       "est.); not chosen because the module's castellations then need hand work"),
        live_quote_with_gerbers=dict(
            read_utc="2026-12-17T09:35Z",
            how="headless Chrome on https://cart.jlcpcb.com/quote, no sign-in: uploaded out/scan-controller-gerbers.zip "
                "(public in this repo), waited for JLC's analysis, switched PCB Assembly on (Economic, top side, 5)",
            detected="Detected 4 layer board of 100x166mm (JLC's own reading of the Gerbers)",
            pcb_5_usd_hasl_with_lead=35.30,
            pcb_lines="Engineering fee $25.00, Board $10.30 (HASL with lead, JLC's default once the Gerbers are read; "
                      "LeadFree HASL adds $5.40, the $40.70 used here)",
            pcba_lines="Components, Extended components fee, SMT Assembly, Hand-soldering labor fee and Manual Assembly "
                       "all read '-' until the BOM and CPL are uploaded",
            next_step="NEXT did not move on without a sign-in, so JLC's own assembled total was not read",
            screenshot="out/jlc_live_pcba_2026-12-17.png",
        ),
        counts=dict(smd_joints_per_board=smd_joints, tht_joints_per_board=tht_joints,
                    unique_smt_parts=len(smt_unique), unique_extended_smt=len(ext_smt_unique)),
        lead_time=dict(
            pcb_fab="3 days 'PCBA Only' (70 h) on the quote page for this 4-layer board (quoted live)",
            assembly="Standard PCBA: 4 days or more (JLC capabilities page); over 90 % finish SMT within 24-48 h of "
                     "PCB fab (JLC's lead-time page)",
            shipping="UPS Express Saver (DDP): 2-4 business days (quote page)",
            door_to_door_days="about 7-10 working days from a paid order (estimate)",
            byu="ME Orders places an order one office day after approval; nothing approved after Fri Dec 18 is placed "
                "before Jan 4 (desktop-lpbf/fast-track/shop/byu_orders.py)",
        ),
    )
    (OUT / "jlc_assembled.json").write_text(json.dumps(res, indent=1) + "\n")
    for a, b, c in rows:
        print(f"{b:9.2f}  {a}  [{c}]")
    print(f"{subtotal:9.2f}  subtotal; + shipping {ship} + tariff {tariff} = {total} for 5 assembled "
          f"({total / BOARDS:.2f} each). Bare 5: {pcb_usd}. Economic alternative subtotal {eco_sub}.")


def _line(parts, ref):
    for ln in parts["lines"]:
        if ref in ln["refs"]:
            return ln
    raise KeyError(ref)


def _line_usd(parts, ref):
    return _line(parts, ref)["line_usd"]


def _pads(parts, ref):
    ln = _line(parts, ref)
    return ln["qty_per_board"] * ln.get("pads_per_part", {}).get("smd", 0)


if __name__ == "__main__":
    main()
