"""Block diagrams of the two boards for later (issue 552): the Pi I/O HAT and the photodiode front end.

    python draw_later.py            # img/hat-block.{dot,svg,png} and img/pd-block.{dot,svg,png}

Needs graphviz's `dot` on the PATH for the images (the .dot files are written either way). Key parts and their live
prices are in later_parts.py; these are concepts for the follow-up pings, not designs.
"""
from __future__ import annotations

import shutil
import subprocess

from draw_phb import BARRIER, BOUGHT, F12, F24, IMG, LOGIC, SAFETY, node

HEAD = ('  node [fontname="Helvetica", fontsize=14, margin="0.12,0.06"];\n'
        '  edge [fontname="Helvetica", fontsize=12, color="#374151"];\n')


def graph(name, title):
    return [f'digraph {name} {{\n',
            '  graph [rankdir=LR, fontname="Helvetica", fontsize=22, nodesep=0.22, ranksep=0.7, splines=true, '
            f'newrank=true, labelloc=t, label=<{title}>];\n', HEAD]


def edges(E):
    return [f'  {a} -> {b} [label="{lab}"{", " + ex if ex else ""}];\n' for a, b, lab, ex in E]


def hat_dot():
    d = graph("HAT", "<b>Pi I/O HAT, for after first coupons</b> (issue 552): a concept. Blue: the Pi's ground. "
                     "Purple: crosses an isolation barrier.<br/>Yellow: the 24 V field side. Green: the isolated "
                     "4-20 mA side. Gray: bought, off the board. Red: the safety chain.")
    d.append(node("pi", "<b>Raspberry Pi 5</b>\nftctl's I/O node\n(pinode.py)", BOUGHT))
    d.append('  subgraph cluster_board { label=<<b>Pi I/O HAT</b>: one board on the Pi\'s 40-pin header, '
             'pluggable terminals on its edges>; style="rounded,bold"; color="#1d4ed8"; penwidth=2;\n')
    d.append('  subgraph cluster_logic { label=<<b>The Pi\'s side</b>>; '
             f'style="rounded,filled"; fillcolor="{LOGIC}"; color="#93c5fd";\n')
    d.append(node("eep", "<b>24LC32</b>: HAT ID EEPROM\n(ID_SD, ID_SC)", "#bfdbfe"))
    d.append(node("wd", "<b>TPS3823-33</b> watchdog:\nno kick, the outputs' enable drops", "#bfdbfe"))
    d.append(node("tc", "<b>6 x MAX31856</b> on SPI1:\ntype K, cold-junction compensation,\n"
                        "open-thermocouple flag", "#bfdbfe"))
    d.append(node("sr", "<b>74HC595</b> on SPI0:\nthe outputs' eight inputs", "#bfdbfe"))
    d.append('  }\n')
    d.append('  subgraph cluster_bar { label=<<b>Isolation barriers</b>>; style="rounded,filled"; '
             f'fillcolor="{BARRIER}"; color="#a78bfa";\n')
    d.append(node("di", "<b>2 x ISO1228</b>: 16 isolated\n24 V inputs, on SPI0", "#ddd6fe"))
    d.append(node("do", "<b>ISO8200BQ</b>: 8 isolated high-side\noutputs, 0.7 A each; OUT_EN from the\n"
                        "watchdog AND a GPIO, pulled low", "#ddd6fe"))
    d.append(node("i2c", "<b>ISO1540</b>: isolated I²C", "#ddd6fe"))
    d.append(node("dc", "<b>R1SX-0505</b>: isolated 5 V", "#ddd6fe"))
    d.append(node("rs485", "<b>ADM2587E</b>: isolated RS-485\nwith its own supply (UART)", "#ddd6fe"))
    d.append('  }\n')
    d.append(f'  subgraph cluster_ai {{ label=<<b>Isolated 4-20 mA side</b>>; style="rounded,filled"; '
             f'fillcolor="{F12}"; color="#4ade80";\n')
    d.append(node("adc", "<b>2 x ADS1115</b>, 16-bit: 8 inputs across\n249 Ω shunts, PTC and TVS on each", "#bbf7d0"))
    d.append('  }\n')
    d.append(f'  subgraph cluster_24 {{ label=<<b>24 V field side</b>>; style="rounded,filled"; fillcolor="{F24}"; '
             'color="#fbbf24";\n')
    d.append(node("in24", "24 V in: fuse, reverse diode,\nTVS; the outputs' supply", "#fde68a"))
    d.append('  }\n')
    d.append('  }\n')
    d.append('  subgraph cluster_off { label=<<b>Bought, off the board</b>>; style="dashed"; color="#6b7280";\n')
    d.append(node("st", "<b>Status contacts</b>, the opto board's ten: SAFETY_OK\n(the G9SE's aux output); the laser's READY,\n"
                        "PS_ACTIVE, EMISSION; LIMIT_OK; ROOM_O2_OK; WATER_OK;\nLID_CLOSED; K1_ON; SIGN_LIT; "
                        "and LOOP_FLOW_OK", BOUGHT))
    d.append(node("rel", "<b>The PLC-RSC relays</b> (they stay) and the\n24 V valves: ARGON, ARGON_LOW, VENT,\n"
                         "TRACE_SAMPLE; HEAT_EN, LEDS, BEACON, BLOWER", BOUGHT))
    d.append(node("o2", "<b>4-20 mA transmitters</b>: box O₂ ppm,\nbox O₂ %, room O₂ (read only),\nfrost point (option); spares", BOUGHT))
    d.append(node("tcs", "<b>Thermocouples</b>, type K, ungrounded:\nwindow ring, beam tube, box air,\n"
                         "stage body, collimator, head entrance", BOUGHT))
    d.append(node("solo", "<b>SOLO PIDs</b> (Modbus RTU)", BOUGHT))
    d.append(node("psu", "<b>SDR-240-24</b>: 24 V CTRL,\non its own fused branch", BOUGHT))
    d.append('  }\n')
    d.append('  subgraph cluster_safe { label=<<b>Safety chain: read, never driven</b>>; style="dashed,filled"; '
             f'fillcolor="{SAFETY}"; color="#dc2626"; fontcolor="#991b1b";\n')
    d.append(node("chain", "G9SE-201, E-stop, interlocks, K1-K7, CN708:\nbought, wired as before. Its aux output\n"
                           "is one isolated input, like any status contact", "#fecaca"))
    d.append('  }\n')
    d += edges([
        ("pi", "eep", "", "dir=both"),
        ("pi", "wd", "kick", ""),
        ("pi", "tc", "SPI1", "dir=both"),
        ("pi", "di", "SPI0", "dir=both"),
        ("pi", "sr", "SPI0", ""),
        ("sr", "do", "IN1-IN8", ""),
        ("pi", "do", "enable", ""),
        ("wd", "do", "enable", ""),
        ("pi", "i2c", "I²C", "dir=both"),
        ("pi", "dc", "5 V", ""),
        ("pi", "rs485", "UART", "dir=both"),
        ("i2c", "adc", "", "dir=both"),
        ("dc", "adc", "5 V", ""),
        ("di", "st", "16 inputs, 11 used", "dir=back"),
        ("do", "rel", "8 outputs, 24 V", ""),
        ("do", "in24", "24 V", "dir=back"),
        ("in24", "psu", "", "dir=back"),
        ("adc", "o2", "loops", "dir=back"),
        ("tc", "tcs", "6 inputs", "dir=back"),
        ("rs485", "solo", "RS-485", "dir=both"),
    ])
    d.append('  { rank=same; eep; wd; tc; sr; }\n')
    d.append('  { rank=same; di; do; i2c; dc; rs485; }\n')
    d.append('  { rank=same; adc; in24; }\n')
    d.append('  { rank=same; st; rel; o2; tcs; solo; psu; }\n')
    d.append('  chain -> pi [style=invis];\n}\n')
    return "".join(d)


def pd_dot():
    d = graph("PD", "<b>Photodiode front end, for after first coupons</b> (issue 552): a concept. The PDA36A2 stays "
                    "for the coaxial channel; the box splits its output<br/>and amplifies the return photodiodes. "
                    "Blue: the box's quiet ±12 V side. Purple: crosses an isolation barrier. Gray: bought, off the "
                    "board. Red: the safety chain.")
    d.append('  subgraph cluster_opt { label=<<b>Bought optics and detector</b> (budget-35k row MON4, after first '
             'coupons)>; style="dashed"; color="#6b7280";\n')
    d.append(node("dich", "<b>DMSP1000</b> short-pass dichroic in\nthe head's input mirror; FBH700-40,\n"
                          "AC254-050-B, P500K pinhole", BOUGHT))
    d.append(node("pda", "<b>PDA36A2</b>: Si, switchable gain,\n0-10 V (it stays)", BOUGHT))
    d.append(node("pick", "the 1070 nm return: a pick-off on\nthe MON4 branch (rank 11), or\n"
                          "issue 451's return ring, ND filter", BOUGHT))
    d.append('  }\n')
    d.append('  subgraph cluster_box { label=<<b>The box</b>: a Hammond 1590BB, one board>; '
             'style="rounded,bold"; color="#1d4ed8"; penwidth=2;\n')
    d.append('  subgraph cluster_q { label=<<b>Quiet side</b>, ±12 V>; '
             f'style="rounded,filled"; fillcolor="{LOGIC}"; color="#93c5fd";\n')
    d.append(node("split", "<b>OPA2810</b>: the split, two\nbuffered copies of the 0-10 V", "#bfdbfe"))
    d.append(node("pd2", "<b>MTPD1346D</b> InGaAs,\n1 mm, at 1070 nm", "#bfdbfe"))
    d.append(node("tia2", "<b>OPA380</b> TIA on 5 V (<b>ADP7118</b>);\na <b>TMUX6104</b> picks 10 kΩ to 10 MΩ\n"
                          "(DIP switch, like the PDA's knob)", "#bfdbfe"))
    d.append(node("buf2", "<b>OPA2810</b> on ±12 V:\nscaled to 0-10 V", "#bfdbfe"))
    d.append(node("cmp", "<b>TLV3501</b> comparator,\n<b>LVC1G74</b> latch: the trip\nholds until the Pi resets it",
                  "#bfdbfe"))
    d.append('  }\n')
    d.append('  subgraph cluster_bar { label=<<b>Isolation barriers</b>>; style="rounded,filled"; '
             f'fillcolor="{BARRIER}"; color="#a78bfa";\n')
    d.append(node("dc", "<b>RS3-2412D</b>: isolated ±12 V,\n3 W, from the 24 V", "#ddd6fe"))
    d.append(node("opto", "<b>2 x TLP291</b>: the trip out;\nthe Pi's reset in", "#ddd6fe"))
    d.append('  }\n')
    d.append('  }\n')
    d.append('  subgraph cluster_off { label=<<b>Bought, off the board</b>>; style="dashed"; color="#6b7280";\n')
    d.append(node("scope", "<b>PicoScope 4824A</b>: the recorder\n(P-09), 12-bit, 20 MS/s shared", BOUGHT))
    d.append(node("mon10", "<b>MON10's front end</b> (closed loop,\noption at 0): 551's isolated\n0-10 V block, reused",
                  BOUGHT))
    d.append(node("gate", "<b>Gate permit</b> (550's section of\n551's board): machine protection", BOUGHT))
    d.append(node("pi", "<b>Raspberry Pi 5</b>: reads the\ntrip, resets the latch", BOUGHT))
    d.append(node("psu", "<b>SDR-240-24</b>: 24 V CTRL", BOUGHT))
    d.append('  }\n')
    d.append('  subgraph cluster_safe { label=<<b>Safety chain: no wire to this box</b>>; style="dashed,filled"; '
             f'fillcolor="{SAFETY}"; color="#dc2626"; fontcolor="#991b1b";\n')
    d.append(node("chain", "G9SE-201, the laser's INTERLOCK pins,\nE-stop, lid, tube and key switches", "#fecaca"))
    d.append('  }\n')
    d += edges([
        ("dich", "pda", "melt-pool light", ""),
        ("pda", "split", "0-10 V, SMA", ""),
        ("pick", "pd2", "the return", ""),
        ("pd2", "tia2", "", ""),
        ("tia2", "buf2", "", ""),
        ("buf2", "cmp", "", ""),
        ("split", "scope", "SMA", ""),
        ("split", "mon10", "SMA (the split)", ""),
        ("buf2", "scope", "SMA", ""),
        ("cmp", "opto", "", ""),
        ("opto", "gate", "trip", ""),
        ("opto", "pi", "trip, reset", "dir=both"),
        ("dc", "psu", "24 V", "dir=back"),
    ])
    d.append('  { rank=same; split; pd2; }\n')
    d.append('  { rank=same; scope; mon10; pi; gate; psu; }\n')
    d.append('  chain -> scope [style=invis];\n}\n')
    return "".join(d)


def render(stem, dot):
    IMG.mkdir(exist_ok=True)
    (IMG / f"{stem}.dot").write_text(dot)
    if not shutil.which("dot"):
        print(f"graphviz's dot is not on the PATH: wrote img/{stem}.dot only")
        return
    for fmt in ("svg", "png"):
        args = ["dot", f"-T{fmt}", str(IMG / f"{stem}.dot"), "-o", str(IMG / f"{stem}.{fmt}")]
        if fmt == "png":
            args.insert(1, "-Gdpi=110")
        subprocess.run(args, check=True)


if __name__ == "__main__":
    render("hat-block", hat_dot())
    render("pd-block", pd_dot())
