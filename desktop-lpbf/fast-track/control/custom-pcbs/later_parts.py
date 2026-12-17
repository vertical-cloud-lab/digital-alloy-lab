"""Key parts of the two boards for later (issue 552): the Pi I/O HAT and the photodiode front end, read live.

    python later_parts.py --live   # read Digi-Key (Product Information v4) now
    python later_parts.py          # rebuild the tables from out/later-parts-live.csv without reading anything

Writes out/later-parts-live.csv and rewrites the hat-parts and pd-parts blocks in README.md. Only the parts that set
the cost and the design are listed; terminals, protection and passives are an estimate line. Digi-Key needs
DIGIKEY_CLIENT_ID / DIGIKEY_CLIENT_SECRET (never printed; a stray byte-order mark is stripped, as in phb_parts.py).
Read-only: nothing is added to a cart or ordered.
"""
from __future__ import annotations

import csv
import pathlib
import sys
import time

import phb_parts as P

HERE = pathlib.Path(__file__).resolve().parent
LIVE = HERE / "out" / "later-parts-live.csv"

# board, function, Digi-Key MPN, qty, scope. HAT quantities are a board. The photodiode front end's are by scope:
# "split" (the PDA36A2's buffered split, one a box), "return" (each return photodiode's channel), "box" (one a box:
# the shield and the ±12 V), and "option" (not counted: a Si diode for a coaxial channel on a later machine).
PARTS = [
    ("hat", "16 isolated 24 V inputs (IEC 61131-2), 8 a chip, read over SPI: the opto board's ten (SAFETY_OK, the "
            "laser's READY, PS_ACTIVE and EMISSION, LIMIT_OK, ROOM_O2_OK, WATER_OK, LID_CLOSED, K1_ON, SIGN_LIT), "
            "LOOP_FLOW_OK and five spare", "ISO1228DFBR", 2, "board"),
    ("hat", "8 isolated high-side outputs, 0.7 A each, with current limit and thermal shutdown, in place of the "
            "Weidmüller MOS modules: ARGON, ARGON_LOW, VENT, TRACE_SAMPLE, HEAT_EN, LEDS, BEACON and BLOWER (VIBRATOR "
            "moves to the piston and hopper board). Parallel inputs; OUT_EN pulled low, so the outputs stay off "
            "until the Pi has written a state and the watchdog runs", "ISO8200BQTR", 1, "board"),
    ("hat", "shift register: SPI0 to the ISO8200BQ's eight parallel inputs (the Pi has too few spare GPIOs)",
            "74HC595PW,118", 1, "board"),
    ("hat", "4-20 mA inputs, 16-bit, 4 a chip, across 249 Ω shunts: box O₂ ppm, box O₂ %, room O₂ (read only: its "
            "alarm relay stays in K4's coil), frost point, and four spare for pressure transducers", "ADS1115IDGSR",
            2, "board"),
    ("hat", "isolated I²C for the 4-20 mA ADC", "ISO1540DR", 1, "board"),
    ("hat", "isolated 5 V for the 4-20 mA side", "R1SX-0505/H-R", 1, "board"),
    ("hat", "type K thermocouples with cold-junction compensation and open-thermocouple detection: the MCC 134's "
            "four and back-reflection rank 10's two", "MAX31856MUD+T", 6, "board"),
    ("hat", "isolated RS-485 with its own supply: the SOLO PIDs and any Modbus device", "ADM2587EBRWZ", 1, "board"),
    ("hat", "watchdog: the outputs' enable drops if ftctl stops kicking it", "TPS3823-33DBVR", 1, "board"),
    ("hat", "the HAT's ID EEPROM (the Pi's ID_SD and ID_SC)", "24LC32AT-I/OT", 1, "board"),
    ("pd", "dual op amp on ±12 V, high-impedance input: the PDA36A2's 0-10 V split into two copies, one to the "
           "PicoScope and one to MON10's front end", "OPA2810IDR", 1, "split"),
    ("pd", "SMA jacks: the PDA36A2 in, two copies out", "132134", 3, "split"),
    ("pd", "InGaAs photodiode, 1 mm, 800-1750 nm, lens-top TO-46: a return photodiode at 1070 nm (the MON4 branch's "
           "pick-off, or one on issue 451's return ring); a Si diode's response falls steeply past 1000 nm",
           "MTPD1346D-100", 1, "return"),
    ("pd", "transimpedance amplifier, 90 MHz gain-bandwidth, 50 pA bias at most, for photodiodes", "OPA380AIDGKR",
           1, "return"),
    ("pd", "4:1 switch, 20 pA off-leakage at most, on the ±12 V: four feedback resistors, 10 kΩ to 10 MΩ, picked "
           "by a DIP switch like the PDA36A2's gain knob", "TMUX6104PWR", 1, "return"),
    ("pd", "low-noise 5 V for the TIA, from the +12 V (the OPA380 runs on 2.7-5.5 V)", "ADP7118ARDZ-5.0-R7", 1,
           "return"),
    ("pd", "dual op amp on ±12 V: the TIA's 0.5-4.4 V scaled to 0-10 V for the PicoScope, and a copy for the trip",
           "OPA2810IDR", 1, "return"),
    ("pd", "SMA jack: the return signal out to the PicoScope", "132134", 1, "return"),
    ("pd", "fast comparator: the trip, against a threshold set at commissioning", "TLV3501AIDBVR", 1, "return"),
    ("pd", "latch: holds the trip until the Pi resets it", "SN74LVC1G74DCUR", 1, "return"),
    ("pd", "optocouplers: the trip out to the gate-permit input (machine protection, not the safety chain), and the "
           "Pi's reset in", "TLP291(GB-TP,SE", 2, "return"),
    ("pd", "isolated ±12 V, 3 W, from the 24 V", "RS3-2412D", 1, "box"),
    ("pd", "cast aluminum box, the shield", "1590BBK", 1, "box"),
    ("pd", "Si PIN photodiode, 7 mm², 420-1120 nm, 72 pF at 0 V: the same TIA with this diode would make a coaxial "
           "channel in place of a PDA36A2 on a later machine", "BPW 34 S-Z", 1, "option"),
]

# lines not read live (estimates), with a low and high value
HAT_EST = [("Pluggable terminals, TVS and fuses on every field line, passives (estimate)", 25, 40),
           ("The PCB and JLC's assembly, a share of an order (estimate)", 40, 80)]
PD_EST = [("Precision feedback resistors, C0G capacitors, other passives (estimate)", 3, 5),
          ("The PCB, a share of an order (estimate)", 5, 10)]

FIELDS = ["board", "function", "mpn", "qty", "scope", "dk_read_utc", "dk_stock", "dk_p1", "dk_p10", "dk_lead_weeks",
          "dk_status", "dk_url", "dk_error"]


def read_live():
    cid, tok = P._dk_token()
    rows = []
    for board, fn, mpn, qty, scope in PARTS:
        r = dict(board=board, function=fn, mpn=mpn, qty=qty, scope=scope,
                 dk_read_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()))
        r.update(P.digikey(mpn, cid, tok))
        rows.append(r)
        time.sleep(0.3)
    LIVE.parent.mkdir(exist_ok=True)
    with open(LIVE, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return rows


def price(r):
    """Each part's unit price: the 10-off price where 10 or more are bought, else the single-unit price."""
    p1, p10 = P.num(r.get("dk_p1")), P.num(r.get("dk_p10"))
    return (p10 if int(r["qty"]) >= 10 and p10 else p1) or 0.0


def table(rows, est, lead):
    L = ["| What it does | Part | Qty | Digi-Key: stock, price at 1 | Extended |", "|---|---|---:|---|---:|"]
    for r in rows:
        if r.get("dk_url"):
            stock = int(float(r["dk_stock"] or 0))
            dk = f"[{r['mpn']}]({r['dk_url']}): {stock:,}, {P.money(r['dk_p1'])}"
            if not stock and r.get("dk_lead_weeks"):
                dk += f", none in stock ({r['dk_lead_weeks']}-week lead)"
            if r.get("dk_status") and r["dk_status"] != "Active":
                dk += f", **{r['dk_status'].lower()}**"
        else:
            dk = f"{r['mpn']}: {r.get('dk_error') or 'no match'}"
        L.append(f"| {lead(r)}{r['function']} | {r['mpn']} | {r['qty']} | {dk} | {P.money(int(r['qty']) * price(r))} |")
    for name, lo, hi in est:
        L.append(f"| {name} | – | – | – | ${lo}-{hi} |")
    return L


# The TIA's bandwidth at each gain, from the OPA380 datasheet (SBOS291, "Transimpedance amplifier" section):
# eq. 1 sets the feedback capacitor for a Butterworth response, 1/(2 pi RF (CF + CSTRAY)) = sqrt(GBW/(4 pi RF CTOT)),
# eq. 2 gives f-3dB = sqrt(GBW/(2 pi RF CTOT)). CSTRAY 0.2 pF is the datasheet's figure for an SMD resistor; where eq. 1
# asks for less than that, the stray capacitance alone sets the pole and the bandwidth is 1/(2 pi RF CSTRAY).
GBW = 90e6            # Hz, OPA380
C_AMP = 1.1e-12 + 3e-12   # differential + inverting-input capacitance, OPA380
C_STRAY = 0.2e-12
DIODES = [("BPW34 S (coaxial)", 72e-12), ("MTPD1346D-100 (return)", 60e-12)]  # at 0 V, from the makers' datasheets
GAINS = [10e3, 100e3, 1e6, 10e6]
TARGET = 100e3        # Hz: "Set the gain for >= 100 kHz bandwidth" (bom-full's note on the PDA36A2)


def tia():
    import math
    L = ["| Gain (feedback resistor) | " + " | ".join(f"{n}: C<sub>F</sub>, bandwidth" for n, _ in DIODES) + " |",
         "|---|" + "---|" * len(DIODES)]
    for rf in GAINS:
        cells = []
        for _, cd in DIODES:
            ctot = cd + C_AMP
            cfs = 1 / (2 * math.pi * rf * math.sqrt(GBW / (4 * math.pi * rf * ctot)))
            f = math.sqrt(GBW / (2 * math.pi * rf * ctot))
            if cfs < C_STRAY:   # the resistor's own capacitance is already more than eq. 1 asks for
                f = min(f, 1 / (2 * math.pi * rf * C_STRAY))
                cf = "none (its stray 0.2 pF)"
            else:
                cf = f"{(cfs - C_STRAY) * 1e12:.1f} pF"
            bw = f"{f / 1e6:.1f} MHz" if f >= 1e6 else f"{f / 1e3:.0f} kHz"
            cells.append(f"{cf}, {'**' + bw + '**' if f < TARGET else bw}")
        g = f"{rf / 1e3:.0f} kV/A" if rf < 1e6 else f"{rf / 1e6:.0f} MV/A"
        L.append(f"| {g} | " + " | ".join(cells) + " |")
    return "\n".join(L)


def main():
    if "--live" in sys.argv:
        rows = read_live()
    else:
        with open(LIVE) as f:
            rows = list(csv.DictReader(f))
    t = sorted(r["dk_read_utc"] for r in rows if r.get("dk_read_utc"))
    span = (t[0] if t[0] == t[-1] else f"{t[0]} to {t[-1]}") if t else ""
    when = f"Read live through Digi-Key's API (v4), {span} UTC." if t else "Not read."

    hat = [r for r in rows if r["board"] == "hat"]
    hat_parts = sum(int(r["qty"]) * price(r) for r in hat)
    lo, hi = hat_parts + sum(e[1] for e in HAT_EST), hat_parts + sum(e[2] for e in HAT_EST)
    H = table(hat, HAT_EST, lambda r: "")
    H.append(f"| **A board** | | | | **${lo:,.0f}-{hi:,.0f}** |")
    H += ["", f"The parts read live come to {P.money(hat_parts)} a board. {when}"]

    pd = [r for r in rows if r["board"] == "pd"]
    tag = {"split": "*The split:* ", "return": "*Each return channel:* ", "box": "*The box:* ",
           "option": "*Option:* "}
    D = table(pd, PD_EST, lambda r: tag[r["scope"]])
    cost = lambda sc: sum(int(r["qty"]) * price(r) for r in pd if r["scope"] == sc)  # noqa: E731
    elo, ehi = sum(e[1] for e in PD_EST), sum(e[2] for e in PD_EST)
    one_lo, one_hi = cost("split") + cost("return") + cost("box") + elo, cost("split") + cost("return") + cost("box") + ehi
    ret = cost("return")
    # a Si coaxial channel: the return channel's TIA and output, with the Si diode and without the trip
    trip = sum(int(r["qty"]) * price(r) for r in pd if r["scope"] == "return"
               and r["mpn"] in ("TLV3501AIDBVR", "SN74LVC1G74DCUR", "TLP291(GB-TP,SE"))
    ingaas = sum(int(r["qty"]) * price(r) for r in pd if r["mpn"] == "MTPD1346D-100")
    si = ret - trip - ingaas + cost("option")
    D.append(f"| **A box: the split and one return channel** | | | | **${one_lo:,.0f}-{one_hi:,.0f}** |")
    D.append(f"| **Each more return channel** | | | | **${ret:,.0f}** |")
    D += ["", f"A Si coaxial channel on the same board, in place of a PDA36A2 ($400.01, BOM), would add about "
              f"${si:,.0f} in parts. {when}"]

    readme = HERE / "README.md"
    txt = readme.read_text()
    txt = P.replace_block(txt, "hat-parts", "\n".join(H))
    txt = P.replace_block(txt, "pd-parts", "\n".join(D))
    txt = P.replace_block(txt, "pd-tia", tia())
    readme.write_text(txt)
    print("\n".join(H), "\n\n", "\n".join(D))


if __name__ == "__main__":
    main()
