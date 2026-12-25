"""The gate review's fixes (PR 653), as edits to round 3's part list. Nothing in round3/ is changed: this file is
applied on top of round3/circuit_a1.py by check_fixes.py, the same way circuit_a1.py is applied on top of design.py.

    apply(D, P, new_passive)              # D = the design module after circuit_a1 ran, P = {ref: part}

Each edit names the finding in README.md that it answers. The two that need a Pico pin are off unless a pin is given,
because every GPIO is in use and which signal gives one up is not mine to choose.
"""

# Finding 6: a FET in Q2's place whose threshold is guaranteed below U27's input threshold. BSS138: 0.8 to 1.5 V
# (onsemi data sheet), SOT-23 with the same pins as the 2N7002 (1 gate, 2 source, 3 drain). Check stock before use.
LOW_VTH_FET = "BSS138"


def apply(D, P, new_passive, greq_b_pin=None, gate_readback_pin=None):
    P.update({p.ref: p for p in D.PARTS})             # circuit_a1.py built P before it added its own parts
    # Finding 1: a second 10 k pull-up on IN1 and on IN2, so one open resistor or joint cannot leave the line on the
    # 1 M pull-ups alone
    D.R("R85", "10k", "+3V3", "IN1", "LOGIC", "PERMIT", note="second pull-up: an open R51 alone changes nothing")
    D.R("R86", "10k", "+3V3", "IN2", "LOGIC", "PERMIT", note="second pull-up: an open R52 alone changes nothing")
    new_passive += ["R85", "R86"]

    # Finding 3: D12 made U21 drain C76 before NARM could fall. A FET driven from ARM_L drains it to GND_L instead.
    D.PARTS[:] = [p for p in D.PARTS if p.ref != "D12"]
    P.pop("D12", None)
    if "D12" in new_passive:
        new_passive.remove("D12")
    D.add("Q3", LOW_VTH_FET, "Device:Q_NMOS_GSD", "Package_TO_SOT_SMD:SOT-23",
          {"1": "ARM_L", "2": "GND_L", "3": "CLAMP_G"}, "LASER", "LASER",
          note="opens the 0-10 V clamp at once when channel B turns on, without loading U21")
    new_passive.append("Q3")

    # Finding 4: C76 returned to +5V_L, so Q1's gate rises with the rail and the clamp is closed from the first instant
    P["C76"].pins["2"] = "+5V_L"

    # Finding 6: Q2's threshold below U27's input threshold at every tolerance
    P["Q2"].value = LOW_VTH_FET

    # Finding 5: RP2350-E9 asks for 8.2 k or less to pull a pad low; R8 and R9 were 100 k
    P["R8"].value = "4.7k"
    P["R9"].value = "4.7k"

    # Finding 2 (needs a Pico pin): channel B asked for by its own pin, so each channel can be tested alone and one
    # bridge at the Pico reaches one channel only. Pick a pin that is not next to pin 11.
    if greq_b_pin:
        P["A1"].pins[greq_b_pin] = "GATE_REQ_B"
        P["R71"].pins["1"] = "GATE_REQ_B"
        D.R("R87", "4.7k", "GATE_REQ_B", "GND", "LOGIC", "WD", note="channel B's request pull-down")
        new_passive.append("R87")

    # Finding 2 (needs a Pico pin): the real gate read back from the laser side through an optocoupler, for the
    # start-of-day test. EL357N(A): 1 anode, 2 cathode, 3 emitter, 4 collector. About 4.5 mA in the LED at 12 V.
    if gate_readback_pin:
        D.R("R88", "2.2k", "GATE_OUT", "GRB_A", "LASER", "LASER", size="0805", note="gate read-back LED, ~4.5 mA")
        D.add("U62", "EL357N(A)", "Isolator:LTV-357T", "Package_SO:SO-4_4.4x3.6mm_P2.54mm",
              {"1": "GRB_A", "2": "GND_L", "3": "GND", "4": "GATE_RB"}, "LASER", "LOGIC_ISO", lcsc="C359074",
              note="GATE_RB low = the laser's gate terminal is high")
        D.R("R89", "10k", "+3V3", "GATE_RB", "LOGIC", "PERMIT")
        P["A1"].pins[gate_readback_pin] = "GATE_RB"
        new_passive += ["R88", "R89", "U62"]
    return new_passive
