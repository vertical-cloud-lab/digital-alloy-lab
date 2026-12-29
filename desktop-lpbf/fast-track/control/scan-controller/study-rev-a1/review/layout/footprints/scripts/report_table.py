#!/usr/bin/env python3
"""Print REPORT.md's table: one row per BOM line, from parts_check.csv.

    python3 report_table.py parts_check.csv scan-controller-bom.csv > bom_table.md

Codes in the "How" column:
  L  JLC's library footprint placed from the CPL row lands on our pads
  T  the maker's data sheet pin table agrees with our symbol's pin names and nets
  K  JLC's library cathode or "+" pad lands on our cathode or "+" pad
  S  the silkscreen mark is at pad 1
  G  JLC's pads sit over the round 2 Gerbers' mask and paste openings
  B  JLC's body outline is on the same side of the pads as ours
"""
import csv
import re
import sys


def ranges(refs):
    out, i = [], 0
    key = [(re.match(r"[A-Z]+", r).group(), int(re.search(r"\d+", r).group())) for r in refs]
    while i < len(refs):
        j = i
        while j + 1 < len(refs) and key[j + 1][0] == key[i][0] and key[j + 1][1] == key[j][1] + 1:
            j += 1
        out.append(refs[i] if j == i else f"{refs[i]}, {refs[j]}" if j == i + 1 else f"{refs[i]}-{refs[j]}")
        i = j + 1
    return ", ".join(out)


def main():
    by = {r["ref"]: r for r in csv.DictReader(open(sys.argv[1], newline=""))}
    print("| Refs | LCSC | Maker part | Our footprint / JLC's package | Pin 1 or polarity | Rotation | How | Data sheet |")
    print("|---|---|---|---|---|---|---|---|")
    for b in csv.DictReader(open(sys.argv[2], newline="")):
        refs = [r.strip() for r in b["Designator"].split(",")]
        rs = [by[r] for r in refs]
        r0 = rs[0]
        kind = r0["class"]
        ok_land = all(r["landing"].startswith("lands") for r in rs)
        ok_ds = all(r["datasheet_check"].startswith(("agrees", "no pin table")) for r in rs)
        pin1 = {r["jlc_pin1_lands_on"].split(" ")[0] for r in rs}
        kpad = {r["jlc_cathode_or_minus_lands_on"].split(" ")[0] for r in rs} - {""}
        silk = all(r["silk_mark_at"].startswith("pad 1") for r in rs)
        how = ["L"]
        if r0["datasheet_pins"]:
            how.append("T")
        if kind == "two-pad, no polarity":
            pol = "no polarity"
        elif kind in ("diode", "LED"):
            how.append("K")
            pol = "OK: cathode on our pad 1"
            if pin1 == {"2"}:
                pol += "; JLC numbers the anode 1"
            if not kpad:
                pol += " (by JLC's footprint mark; its symbol has no pin names)"
            elif kpad != {"1"}:
                pol = "CHECK: cathode on our pad " + "/".join(sorted(kpad))
        elif kind == "polarized capacitor":
            how.append("K")
            pol = "OK: + on our pad 1 (+24V)" if pin1 == {"1"} else "CHECK"
        elif kind == "switch":
            pol = "OK: A-B on BTN_RC, C-D on GND; a half turn is the same circuit"
        else:
            pol = "OK: pin 1 on our pad 1" if pin1 == {"1"} else "CHECK: JLC pad 1 on our pad " + "/".join(sorted(pin1))
            if r0["datasheet_pins"]:
                pol += "; pin table agrees" if ok_ds else "; PIN TABLE DIFFERS"
        if silk:
            how.append("S")
        elif kind != "two-pad, no polarity":
            pol += "; no silkscreen mark"
        how += ["G", "B"]
        cover = min(float(r["least_cover_any_number"]) for r in rs)
        holes = [float(r["tht_hole_offset_mm"]) for r in rs if r["tht_hole_offset_mm"]]
        d = "/".join(sorted({r["cpl_minus_board"] for r in rs}))
        rot = ("OK" if ok_land else "CHECK") + f": CPL - board = {d}, "
        rot += (f"holes within {max(holes):.2f} mm" if holes else f"pads covered {cover:.2f} or more")
        ds = f"[link]({r0['datasheet_url']})" if r0["datasheet_url"] else "none found"
        if r0["datasheet_where"]:
            ds += ": " + r0["datasheet_where"]
        elif r0["datasheet_check"].startswith("agrees:"):
            ds += ": " + r0["datasheet_check"][8:]
        maker = r0["maker"]
        if "(" in maker and len(maker) > 16:  # drop a long company name in parentheses, keep "ST(Semtech)"
            maker = maker.split("(")[0].strip()
        maker = maker.replace("Jiangsu Changjing Electronics Technology Co., Ltd.", "JSCJ")
        cells = [ranges(refs), r0["lcsc"], f"{r0['maker_part']} ({maker})", f"{r0['kicad_footprint']} / {r0['jlc_package']}", pol, rot,
                 " ".join(how), ds]
        print("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")


if __name__ == "__main__":
    main()
