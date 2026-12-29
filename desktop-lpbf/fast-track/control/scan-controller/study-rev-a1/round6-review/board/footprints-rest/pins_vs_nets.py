#!/usr/bin/env python3
"""Round 6 fresh board review, "the rest of the semiconductors": the makers' pin functions (typed in below from the
data sheet pages named in SOURCES) beside the nets the board puts on those pin numbers (read from the board dump),
and the JLCPCB library's name for the same pad (from jlc_pins_vs_board.py's output).

usage: python3 -I pins_vs_nets.py <board dump json> <jlc_pins_vs_board json> <package_vs_pads json>
                                  <lcsc sources json> <maker sources json> <out results json>
"""
import json
import sys

# part group -> (refs, {pin number: maker's function}, data sheet key, page with the pin table or drawing)
MAKER = {
    "SS210 (MDD), SMA": (["D1"], {"1": "cathode (band end)", "2": "anode"}, "C14996", "p1"),
    "SMBJ58A-13-F (Diodes Inc.), SMB, unidirectional": (["D2"], {"1": "cathode (band end)", "2": "anode"}, "C135085", "p1, p5"),
    "B5819W (JSCJ), SOD-123": (["D3"], {"1": "cathode (marking bar, '-')", "2": "anode ('+')"}, "C8598", "p1, p3"),
    "SMAJ12A (MDD), SMA, unidirectional": (["D10"], {"1": "cathode (band end)", "2": "anode"}, "C113957", "p1, p2"),
    "SMAJ15A (MDD), SMA, unidirectional": (["D11"], {"1": "cathode (band end)", "2": "anode"}, "C113957", "p1, p2"),
    "PSM712-LF-T7 (ProTek), SOT-23": (["D20", "D21", "D22", "D23", "D25"],
                                      {"1": "line 1 (+12 V / -7 V against pin 3)", "2": "line 2 (same)",
                                       "3": "common, to ground"}, "C32677", "p1, p2, p5"),
    "1N4148W (Semtech Electronics), SOD-123": (["D51", "D52", "D53", "D54"], {"1": "cathode (band end)", "2": "anode"},
                                               "C81598", "p1, p3"),
    "KT-0603G green LED (KENTO)": (["D4", "D7", "D8", "D41", "D42", "D43", "D60", "D61", "D62"],
                                   {"1": "cathode (maker's terminal 2, '-', marked end)",
                                    "2": "anode (maker's terminal 1, '+')"}, "C12624", "p2, p6"),
    "KT-0603R red LED (KENTO)": (["D5", "D9"], {"1": "cathode (maker's terminal 2, '-', marked end)",
                                                "2": "anode (maker's terminal 1, '+')"}, "C2286", "p2, p6"),
    "KT-0603Y yellow LED (KENTO)": (["D6"], {"1": "cathode (maker's terminal 2, '-', marked end)",
                                             "2": "anode (maker's terminal 1, '+')"}, "C2287", "p2, p6"),
    "2N7002 (JSCJ), SOT-23": (["Q1"], {"1": "GATE", "2": "SOURCE", "3": "DRAIN"}, "C8545", "p1, p4"),
    "78L05 (UMW), SOT-89": (["U22"], {"1": "Output", "2": "GND (and tab)", "3": "Input"}, "C347258", "p1, p16, p17, p21"),
    "AMS1117-3.3 (AMS), SOT-223": (["U30"], {"1": "Ground/Adjust", "2": "VOUT (and tab)", "3": "VIN"}, "ams1117", "p1, p7"),
    "REF3025AIDBZR (TI), SOT-23": (["U25"], {"1": "IN", "2": "OUT", "3": "GND"}, "C11334", "p1, p15"),
    "DAC8551IADGKR (TI), VSSOP-8": (["U24"], {"1": "VDD", "2": "VREF", "3": "VFB", "4": "VOUT", "5": "SYNC (active low)",
                                              "6": "SCLK", "7": "DIN", "8": "GND"}, "dac8551", "p3, p28"),
    "OPA197IDR (TI), SOIC-8": (["U26"], {"1": "NC", "2": "-IN", "3": "+IN", "4": "V-", "5": "NC", "6": "OUT", "7": "V+",
                                         "8": "NC"}, "opa197", "p3, p4, p50"),
    "UCC27517DBVR (TI), SOT-23-5": (["U27"], {"1": "VDD", "2": "GND", "3": "IN+", "4": "IN-", "5": "OUT"}, "ucc27517",
                                    "p4, p31"),
    "SP3485EN-L/TR (MaxLinear), NSOIC-8": (["U33", "U34", "U35", "U36", "U38"],
                                           {"1": "RO", "2": "RE (active low)", "3": "DE (active high)", "4": "DI",
                                            "5": "GND", "6": "A, non-inverting", "7": "B, inverting", "8": "VCC"},
                                           "sp3485", "p4, p8"),
    "74LVC1G123DC (Nexperia), VSSOP8 SOT765-1": (["U10", "U12", "U51", "U52"],
                                                 {"1": "A (active low, falling-edge trigger)", "2": "B (rising-edge trigger)",
                                                  "3": "CLR (active low reset, rising-edge trigger)", "4": "GND", "5": "Q",
                                                  "6": "CEXT", "7": "REXT/CEXT", "8": "VCC"}, "C77273", "p3, p4, p18"),
    "SN74LVC1G08DBVR (TI), SOT-23-5": (["U11", "U13", "U54"], {"1": "A", "2": "B", "3": "GND", "4": "Y", "5": "VCC"},
                                       "sn74lvc1g08", "p3, p40"),
    "SN74LVC1G02DBVT (TI), SOT-23-5": (["U50"], {"1": "A", "2": "B", "3": "GND", "4": "Y", "5": "VCC"}, "sn74lvc1g02",
                                       "p3, p26"),
    "SN74LVC3G14DCUR (TI), VSSOP-8 (DCU)": (["U53"], {"1": "1A", "2": "3Y", "3": "2A", "4": "GND", "5": "2Y", "6": "3A",
                                                       "7": "1Y", "8": "VCC"}, "sn74lvc3g14", "p1, p15"),
    "SN74LVC1G11DBVR (TI), SOT-23-6": (["U55", "U57"], {"1": "A", "2": "GND", "3": "B", "4": "Y", "5": "VCC", "6": "C"},
                                       "sn74lvc1g11", "p3, p34"),
    "SN74LVC1G175DBVR (TI), SOT-23-6": (["U56"], {"1": "CLK", "2": "GND", "3": "D", "4": "Q", "5": "VCC",
                                                  "6": "CLR (active low)"}, "sn74lvc1g175", "p3, p25"),
}


def main(dump, landing, pkg, lcsc_src, maker_src, out):
    board = {f["ref"]: f for f in json.load(open(dump))["footprints"]}
    land = json.load(open(landing))
    src = {}
    for k, v in json.load(open(lcsc_src)).items():
        if "sha256" in v:
            src[k] = dict(url=v["url"], sha256=v["sha256"], bytes=v["size"])
    for k, v in json.load(open(maker_src)).items():
        if v.get("head") == "%PDF-":
            src[k] = dict(url=v["url"], sha256=v["sha256"], bytes=v["size"])
    res = dict(pins={}, package_vs_pads=json.load(open(pkg)), jlc_library_landing=land, sources=src)
    for name, (refs, pins, key, pages) in MAKER.items():
        rows = []
        for ref in refs:
            f = board[ref]
            nets = {}
            for p in f["pads"]:
                nets.setdefault(p["num"], set()).add(p["net"])
            lib = {}
            for l in land.get(ref, {}).get("lands", []):
                lib.setdefault(l["board_pad"], []).append(f"{l['lib_pad']}={l['lib_name']}")
            rows.append(dict(ref=ref, at=[f["x"], f["y"], f["rot"]],
                             pins={n: dict(maker=pins.get(n, "?"), net=sorted(nets[n]), jlc_library=lib.get(n, []))
                                   for n in sorted(nets, key=int)}))
        res["pins"][name] = dict(refs=refs, data_sheet=key, pages=pages, rows=rows)
        print("##", name, "|", key, pages)
        for r in rows:
            print("  ", r["ref"], "; ".join(f"{n} {v['maker']} -> {','.join(v['net'])} [{'/'.join(v['jlc_library'])}]"
                                             for n, v in r["pins"].items()))
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:7])
