"""BYU-side hours for the controls and electrical, per subsystem and per option, so rows add up within a design.

ALL RATES ARE ESTIMATES. No source in the repo gives wiring or panel hours; the schedule files give only task durations,
also estimates: `fast-track/cad/ft_progression.py` (used by `flat/schedule_flat.py`) has "S2 interlocks wired and
proven" 1-2 working days, "FT-0 purge and heat (O2 log)" 1-2 and "FT-1 re-commission" 1-2 (purge, heat both, home the
stages, interlocks); `fast_track.py` COMMON has "RTC4 card + PC and software" 3-7 days of delivery. The counts below
come from the design: `fast-track/control/io-list.csv` (78 rows) and `fast-track/cad/out/electrical.json` (FT-1: 80
devices drawn, 19 cables: 14 cut and terminated at BYU, 2 bought made up, 3 hoses).

hours = terminations x rate + devices mounted x rate + cables made x rate + bought cables x rate
        + I/O points checked x rate + fixed tasks + software bring-up
Rates (h), low / expected / high:
- a terminated conductor end (cut, strip, ferrule or crimp, label, land, pull-test): 0.055 / 0.07 / 0.12. Calibrated
  against the one published per-wire figure Edison found (edison/wiring-hours-and-fla/): 266 s, 4.4 min, to install one
  two-ended wire by hand in a production cabinet shop (Brisse et al. 2025, doi:10.1007/978-3-031-93891-7_37; Froehlig et
  al. 2025, doi:10.1016/j.procir.2025.02.193), or 2.2 min a conductor end. Low = 1.5x that (Edison's first-of-a-kind
  penalty is 1.5-2.5x, an estimate; the low was 0.04 h, 1.1x, before the check); expected 1.9x; high 3.3x
- a DIN-rail or panel device mounted, with its share of rail and duct: 0.10 / 0.20 / 0.30
- a field cable made at BYU (both ends, sleeve, gland, continuity check): 0.5 / 1.0 / 1.5
- a bought made-up cable routed and plugged: 0.1 / 0.2 / 0.3
- an I/O point checked end to end at commissioning: 0.08 / 0.15 / 0.25
A UL 508A panel shop builds the in-panel part of every subsystem (IN_PANEL share of its terminations and devices);
BYU still makes the field cables, checks the I/O and commissions.
"""
from __future__ import annotations

import copy

RATE = dict(term=(0.055, 0.07, 0.12), device=(0.10, 0.20, 0.30), cable_made=(0.5, 1.0, 1.5),
            cable_bought=(0.1, 0.2, 0.3), io_check=(0.08, 0.15, 0.25))

# Subsystems as drawn (FT-1). terms: conductor ends; devices: mounted parts; fixed and software: (low, exp, high) h.
AS_DRAWN = {
    "panel": dict(terms=145, devices=12, cables_made=1, cables_bought=0, io=0, fixed=(4, 6, 10), software=(0, 0, 0),
                  what="enclosure prep (holes, glands, rails, duct), cord, Q1-Q4, six supplies, 24 V and PE distribution"),
    "io": dict(terms=128, devices=19, cables_made=3, cables_bought=0, io=78, fixed=(0, 0, 0), software=(2, 4, 8),
               what="Pi 5, MCC 134 + MCC 128, 8 MOS modules, 8 relays, opto board, RS-485; 78 I/O points checked"),
    "safety": dict(terms=66, devices=12, cables_made=4, cables_bought=0, io=0, fixed=(2, 4, 8), software=(0, 0, 0),
                   what="G9SE-201, K1-K4, station (E-stop, key, reset, lamp), 7 two-channel devices; chain proof and "
                        "drop-time check (control/README §5 step 4)"),
    "heaters": dict(terms=60, devices=4, cables_made=2, cables_bought=0, io=0, fixed=(1, 2, 4), software=(0, 0, 0),
                    what="2 zones: SSRs, SOLO limits, K1/K2, 8 cartridges; first heat and limit trip test"),
    "laser": dict(terms=12, devices=0, cables_made=2, cables_bought=0, io=0, fixed=(4, 8, 12), software=(2, 4, 8),
                  what="control cable, interlock loops; the laser's arrival checks (control/README §5 steps 1-3)"),
    "scan": dict(terms=18, devices=0, cables_made=2, cables_bought=0, io=0, fixed=(0, 0, 0), software=(2, 4, 8),
                 what="DB-25 XY2-100 to the head, +-15 V; the card's driver and first list with the key off"),
    "pc": dict(terms=0, devices=0, cables_made=0, cables_bought=2, io=0, fixed=(4, 8, 16), software=(0, 0, 0),
               what="supervisor bring-up on the real hardware: ports, DLLs, stages over USB, dry runs"),
}
IN_PANEL = {"panel": 1.0, "io": 0.85, "safety": 0.6, "heaters": 0.6, "laser": 0.3, "scan": 0.3, "pc": 0.0}

# Options: changes to one subsystem (plain keys replace; "d_" keys add). The note says what drives the change.
OPTIONS = {
    # I/O node
    "io_pi_node": ("io", {}, "as drawn; ftctl/hw/pinode.py exists, tested on gpiozero's mock pins"),
    "io_click_ziplink": ("io", dict(terms=60, devices=8, cables_bought=4, software=(16, 24, 40)),
                         "CLICK PLUS + 5 modules on ZIPLink cables and feed-through modules replace the MOS modules, "
                         "relays and opto board; a new Modbus TCP backend and a small watchdog rung"),
    "io_groov_rio": ("io", dict(terms=56, devices=3, software=(12, 20, 32)),
                     "field wires land on the RIOs' own terminals (2-3 units); new Modbus TCP or REST backend"),
    "io_labjack": ("io", dict(terms=100, devices=6, cables_bought=1, software=(8, 16, 24)),
                   "T7 + CB37 + relay board; new LJM backend"),
    "io_revpi": ("io", dict(terms=100, devices=8, software=(12, 20, 32)),
                 "Connect S + DIO + 2 AIO on their own rail bus; 4 TC transmitters to wire; new process-image backend"),
    "io_opta": ("io", dict(terms=90, devices=6, software=(16, 28, 48)),
                "Opta + expansions; new Modbus TCP backend and a PLC-side program"),
    # scan card
    "scan_rtc4": ("scan", {}, "as drawn; ftctl/hw/rtc4.py exists, checked against SCANLAB's RTC4expl.h"),
    "scan_rtc5_conv": ("scan", dict(d_terms=8, d_devices=1, d_cables_bought=1),
                       "hw/rtc5.py exists; plus the XY2-100 converter's supply and cable"),
    "scan_opal": ("scan", dict(d_terms=20, d_devices=2, d_cables_made=1, software=(80, 140, 240)),
                  "Teensy firmware (pre-alpha upstream), RS-422 line drivers, host protocol, timing checks"),
    "scan_jcz": ("scan", dict(d_terms=10, d_devices=1, d_cables_bought=1, software=(20, 40, 80)),
                 "new backend from the open galvo-plotter work; map its laser outputs to a CW laser's analog power"),
    # laser
    "laser_ylr_ac": ("laser", {}, "hw/ylr_ac.py (this run): RS-232 or Ethernet; the YLR command set"),
    "laser_ylr_sm_eos": ("laser", dict(d_terms=8, d_cables_made=1),
                         "the YLR-AC driver's command set; the EOS unit's connectors to confirm on the unit"),
    "laser_spi": ("laser", dict(d_terms=6, d_cables_made=1, software=(16, 28, 40)),
                  "new backend for SPI's protocol (its interface manual not read)"),
    "laser_analog_only": ("laser", dict(d_terms=12, d_devices=1, d_cables_made=1, software=(8, 16, 24)),
                          "JPT/Raycus: analog power, gate, enable and alarm pins to the I/O node; no serial status"),
    "laser_ylm": ("laser", dict(d_terms=14, d_devices=2, d_cables_made=1, software=(8, 12, 20)),
                  "YLM: a 48 V supply to mount and wire; its own control protocol to confirm"),
    # safety logic
    "safety_g9se": ("safety", {}, "as drawn; ftctl/interlock.py models it"),
    "safety_pnoz_s4": ("safety", dict(d_terms=2), "fixed wiring like the G9SE"),
    "safety_lg5924": ("safety", dict(d_terms=2), "fixed wiring like the G9SE"),
    "safety_sc10": ("safety", dict(d_terms=-4, software=(2, 4, 8)),
                    "configured in Banner's software; K3's job moves into it"),
    "safety_xs26": ("safety", dict(d_terms=-4, d_devices=1, software=(4, 8, 16)), "configured safety controller"),
    # panel
    "panel_diy": ("panel", {}, "as drawn"),
    "panel_diy_premade": ("panel", dict(premade=True), "molded D-sub cables, M12 cordsets and a made-up mains cord "
                                                       "bought, not made: 6 of 14 field cables"),
    "panel_shop": ("panel", dict(shop=True, fixed=(8, 12, 20)),
                   "a UL 508A shop builds and labels the in-panel part of every subsystem; BYU writes the spec, "
                   "reviews the drawings and lands the field cables"),
}


def _sub_hours(s):
    out = []
    for i in range(3):
        out.append(s["terms"] * RATE["term"][i] + s["devices"] * RATE["device"][i] +
                   s["cables_made"] * RATE["cable_made"][i] + s["cables_bought"] * RATE["cable_bought"][i] +
                   s["io"] * RATE["io_check"][i] + s["fixed"][i] + s["software"][i])
    return [round(x, 1) for x in out]


def apply(subs, key):
    """subs with option `key` applied (a deep copy)."""
    subs = copy.deepcopy(subs)
    name, ch, _ = OPTIONS[key]
    s = subs[name]
    if ch.get("shop"):
        for n, t in subs.items():
            t["terms"] = round(t["terms"] * (1 - IN_PANEL[n]))
            t["devices"] = round(t["devices"] * (1 - IN_PANEL[n]))
        s["fixed"] = ch["fixed"]
        return subs
    if ch.get("premade"):
        moved = 6
        for n in ("scan", "laser", "safety", "io", "heaters", "panel"):
            k = min(subs[n]["cables_made"], moved)
            subs[n]["cables_made"] -= k
            subs[n]["cables_bought"] += k
            subs[n]["terms"] = max(0, subs[n]["terms"] - 6 * k)
            moved -= k
            if not moved:
                break
        return subs
    for k, v in ch.items():
        if k.startswith("d_"):
            s[k[2:]] += v
        else:
            s[k] = v
    return subs


def design_hours(io="io_pi_node", scan="scan_rtc4", laser="laser_ylr_ac", safety="safety_g9se", panel="panel_diy"):
    """Hours per subsystem and in total for one combination (low, expected, high)."""
    subs = copy.deepcopy(AS_DRAWN)
    for key in (io, scan, laser, safety, panel):
        subs = apply(subs, key)
    per = {n: _sub_hours(s) for n, s in subs.items()}
    total = [round(sum(h[i] for h in per.values()), 1) for i in range(3)]
    return dict(per_subsystem=per, total=total, subsystems=subs)


def option_hours(key):
    """The BYU hours that belong to this option's row and the whole design's hours with everything else as drawn.

    For I/O, scan, laser and safety options the row carries its own subsystem's hours. For the panel options the row
    carries the panel's hours plus the change the option makes in every other subsystem (the shop takes the in-panel
    work from all of them), so a design's rows still add up to its total."""
    name = OPTIONS[key][0]
    d = design_hours(**{name: key})
    base = design_hours()
    if name == "panel":
        own = [round(base["per_subsystem"]["panel"][i] + d["total"][i] - base["total"][i], 1) for i in range(3)]
    else:
        own = d["per_subsystem"][name]
    return dict(own=own, design_total=d["total"], note=OPTIONS[key][2],
                software=list(OPTIONS[key][1].get("software", AS_DRAWN[name]["software"])))


def fixed_rows():
    """Subsystems that have no option in this run (heaters, PC bring-up): their hours as drawn."""
    b = design_hours()
    return {n: b["per_subsystem"][n] for n in ("heaters", "pc")}


if __name__ == "__main__":
    b = design_hours()
    print("as drawn, per subsystem (h low/exp/high):")
    for n, h in b["per_subsystem"].items():
        print(f"  {n:8s} {h}   {AS_DRAWN[n]['what']}")
    print(f"  total    {b['total']}  ({sum(s['terms'] for s in AS_DRAWN.values())} terminations)")
    for k in OPTIONS:
        o = option_hours(k)
        print(f"{k:20s} own {o['own']}  design total {o['design_total']}")
