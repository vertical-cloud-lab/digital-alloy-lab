"""FT-1's laser interlock chain: ISO 13849-1 performance level of each safety function (issue 494).

Writes out/pl.json and prints the tables in safety-pl.md. The method is ISO 13849-1's simplified one (2015 numbering):

- each input device's MTTFd from its B10d and how often it is operated (Annex C: MTTFd = B10d / (0.1 nop)), capped at
  100 years for a Category 3 channel; T10d = B10d / nop is how long it may stay in service;
- the input subsystem's PL from its category, DCavg and MTTFd (Table 7);
- the subsystems in series (input devices, the safety relay, the laser's own interlock) combined by their PLs alone
  (Table 11: the lowest PL, lowered one step if more than three subsystems share it for PL d or e, more than two for
  PL b or c), because neither Omron's nor IPG's PFHd is in the repo;
- ISO/TR 24119 for the series chain, counting guards (the lid and the beam tube's two half-shells), not contacts, with its
  footnote: DC is none when guards are foreseeably open together in normal use or service (the repo's reading,
  ../../pareto/controls/edison/series-fault-masking/answer.md);
- the risk graph's F1 test on exposure as well as frequency (2015 A.2.2);
- the common-cause score (Annex F, Table F.1), which a Category 3 or 4 design must bring to 65 points or more.

Every number is labeled in DATA: 'source' (read), 'standard' (ISO 13849-1 as commonly quoted: the standard is
paywalled, so check the values against a licensed copy), or 'estimate' (ours).
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "pl.json")

YEAR_DAYS = 250          # build days a year (estimate)
MISSION_Y = 20           # ISO 13849-1's default mission time, years
CAP_Y = 100              # MTTFd cap for Categories B, 1, 2, 3 (2015)

# The input devices of the chain (control/README.md §2.1, io-list S-08 to S-12). ops_day: operations each build day,
# the daily proof test included; ops_extra: operations a year besides (service, real stops). All estimates.
DEVICES = {
    "lid": dict(part="Omron D4NS-2CF + D4DS-K1 (2 NC direct opening, 1 NO)", b10d=2.0e6,
                b10d_basis="standard: Table C.1, position switch with a separate actuator (20,000,000 without one); "
                           "Omron's own B10d for the D4NS not found",
                ops_day=4 + 1, ops_extra=0,
                ops_basis="estimate: opened to load and unload four times a build day, plus the proof test"),
    "beam tube": dict(part="Omron D4NS-2CF + D4DS-K1, one on each half-shell (PR 506's wiring/cores.py, J1)",
                      b10d=2.0e6, b10d_basis="as the lid",
                      ops_day=4 + 1, ops_extra=12,
                      ops_basis="estimate: each half comes off whenever the lid opens (beat 7.0015), plus the proof "
                                "test and a dozen services a year"),
    "E-stop": dict(part="IDEC XW1E-BV403M-R (3 NC direct opening)", b10d=1.0e5,
                   b10d_basis="standard: Table C.1, emergency stop device; IDEC's own B10d not found",
                   ops_day=1, ops_extra=50, ops_basis="estimate: the proof test, plus 50 real stops a year"),
    "key": dict(part="key switch: io-list S-11 has 3 NO, bom-full B0435 an IDEC HW1K-2PB11 (1 NO + 1 NC); the chain "
                     "needs two NC that open positively in OFF, plus the NO for the laser's remote key", b10d=1.0e5,
                b10d_basis="estimate: no Table C.1 row for key switches; taken as the E-stop's (not supported for NO "
                           "contacts, which aren't direct opening: specify NC blocks that open positively in OFF)",
                ops_day=2 + 1, ops_extra=0, ops_basis="estimate: on and off once a build day, plus the proof test"),
}

# The safety relay and the laser: certified or stated subsystems
G9SE = dict(part="Omron G9SE-201", pl="e", cat=4,
            basis="source: Omron's instruction sheet (EN ISO 13849-1:2015 PL e, Category 4; IEC/EN 62061 SIL 3); "
                  "its PFHd is not on the sheet")
# The relay for the tube's switch(es): the safety run's cheaper pick (pareto/controls CTL-SAFE-LG5925)
DOLD = dict(part="Dold LG5925-48-61-24 (2 channels, 3 NO positively guided + 1 NC monitor, manual or automatic "
                 "restart)", pl="e", usd=143.00,
            basis="source: AutomationDirect's page, read 2026-12-17 10:08 UTC: $143.00, in stock; PL e per Dold "
                  "(pareto/controls/options.csv CTL-SAFE-LG5925)")
LASER = dict(part="IPG YLR-400-SM-EOS interlock loops (24-pin 1-4 and 2-3)", pl="d", cat=3, b10d=1.0e7,
             basis="source: IPG's YLR guide, pp. 43-44, as recorded in control/io-list.csv L-02 (ISO 13849-1 "
                   "Category 3, PL d); p. 43 on ManualsLib also gives a B10d of about 10^7 (digits garbled in the "
                   "extract) at 50 cycles/min. Generic to the series: its PFHd is not given, and whether it covers the "
                   "2015 EOS OEM unit is the open question CTL-OUT-IPG")

# DC of the input devices: the G9SE compares its two channels at every operation of a device and latches on a
# mismatch (Table E.1, cross monitoring without a dynamic test: 0-99 % depending on how often the signal changes).
# The devices share one channel pair in series, so ISO/TR 24119's fault masking caps it.
SERIES_DEVICES = 6       # per channel, as the first pass counted them: E-stop, lid, beam tube, key, two bimetals (S-02)
GUARDS = 3               # interlocked movable guards in the string: the lid and the beam tube's two half-shells, each
                         # with its own D4NS in PR 506's wiring (wiring/cores.py, J1: "one per half-shell", in series)
TUBE_SWITCHES = 2        # the half-shells come off together on every build, so on one relay of their own they still
                         # mask each other
FREQUENT = 0             # guards operated more than once an hour (the lid: about 4 a build day)
# The lid can't open with the beam tube in place: its half-shells slide off first, which opens the tube's switch
# (video/every-step/ch7/STORYBOARD.md, beat 7.0015). So the two guards are open together on every build.
MASKING_FORESEEABLE = (True, "source: every-step video, beat 7.0015: 'The lid can't open with the beam tube in place'; "
                             "service also takes the tube off with the lid open")


def tr24119_max_dc(n_guards, n_frequent, masking_foreseeable=False):
    """ISO/TR 24119's simplified table as the repo's sources quote it (unverified against the TR), by guards:
    0 frequently used: 2-4 guards medium (90 %), 5-30 low (60 %), over 30 none; 1 frequently used: 1 more guard
    medium, 2-4 more low, 5 or more none; 2 or more frequently used: none. Its footnote overrides the table: DC is
    none when guards are foreseeably open together in normal use or service. One guard alone can't mask another."""
    if masking_foreseeable and n_guards >= 2:
        return "none", 0.0
    if n_frequent == 0:
        if n_guards <= 4:
            return "medium", 0.90
        if n_guards <= 30:
            return "low", 0.60
        return "none", 0.0
    if n_frequent == 1:
        more = n_guards - 1
        return ("medium", 0.90) if more <= 1 else ("low", 0.60) if more <= 4 else ("none", 0.0)
    return "none", 0.0


# The risk graph's F (2015 A.2.2): F1 only if access is no more often than once in 15 min AND the accumulated exposure
# is at most 1/20 of the operating time. Exposure: the lid open (every-step video ch7: preparation 55-84 min and
# unloading 51-85 min a build, in a day of about 8 h; how much of that the lid is open is our estimate).
EXPOSURE = dict(lid_open_min=(30, 90), day_min=480, limit=1 / 20,
                basis="estimate: the lid open for 30-90 min of a build day's preparation and unloading (ch7: 55-84 "
                      "and 51-85 min), against a day of about 8 h; the review's bound: four openings of over 6 min")


# Table 7 (2015): PL from category, DCavg and MTTFd (low 3-10 y, medium 10-30 y, high 30-100 y)
TABLE7 = {
    ("B", "none"): dict(low="a", medium="b", high=None),
    ("1", "none"): dict(low=None, medium=None, high="c"),
    ("2", "low"): dict(low="a", medium="b", high="c"),
    ("2", "medium"): dict(low="b", medium="c", high="d"),
    ("3", "low"): dict(low="b", medium="c", high="d"),
    ("3", "medium"): dict(low="c", medium="d", high="d"),
    ("4", "high"): dict(low=None, medium=None, high="e"),
}
PLS = "abcde"


def mttfd_band(y):
    return "high" if y >= 30 else "medium" if y >= 10 else "low" if y >= 3 else "not allowed"


def combine(pls):
    """Table 11 (2015): the lowest PL of subsystems in series, one step lower if more than three share it (PL d or e)
    or more than two (PL b or c); PL a shared by more than three is not allowed."""
    low = min(pls, key=PLS.index)
    n = sum(1 for p in pls if p == low)
    limit = 3 if low in "ade" else 2
    if n > limit:
        if low == "a":
            return None, low, n
        return PLS[PLS.index(low) - 1], low, n
    return low, low, n


def input_pl(dc_band, mttfd_band, well_tried):
    """The input subsystem's best category and PL: Category 3 needs DCavg low or better; without it, Category 1 if
    the devices are well tried (MTTFd high), else Category B (MTTFd counted at most medium)."""
    if dc_band in ("low", "medium"):
        return "3", TABLE7[("3", dc_band)][mttfd_band]
    if well_tried and mttfd_band == "high":
        return "1", "c"
    return "B", TABLE7[("B", "none")]["medium" if mttfd_band == "high" else mttfd_band]


# Annex F, Table F.1 (points; 65 or more needed for Categories 2, 3, 4)
CCF = [
    ("1 Separation of the channels' signal paths", 15, False,
     "not claimed as drawn: both channels share the devices' cables. Claimable if each channel runs in its own "
     "cable, or the cores are sheathed apart, from each device to the G9SE"),
    ("2 Diversity (different technologies in the two channels)", 20, False, "no: the two channels are alike"),
    ("3.1 Protection against overvoltage, overcurrent, overtemperature", 15, True,
     "the 24 V control supply is fused (Q3) and PELV; contacts run far below rating (24 V, 5 mA)"),
    ("3.2 Well-tried components", 5, True,
     "direct-opening switches (IEC 60947-5-1 Annex K), a certified safety relay"),
    ("4 FMEA or similar to avoid common-cause failures in design", 5, True,
     "control/README.md §2.2: the contact-level check of every single fault, and this note"),
    ("5 Designers trained in common-cause failures", 5, True,
     "claimable only if whoever signs the chain off has had that training (ask EHS who validates it)"),
    ("6.1 Contamination and EMC per the relevant standards", 25, True,
     "passive switches, the G9SE tested to its EMC standards, wiring in metal cabinets and conduit"),
    ("6.2 Other environment: temperature, shock, vibration, humidity", 10, True,
     "IP67 switches indoors, within their ratings"),
]


def main():
    rows = []
    for name, d in DEVICES.items():
        nop = d["ops_day"] * YEAR_DAYS + d["ops_extra"]
        mttfd = d["b10d"] / (0.1 * nop)
        t10d = d["b10d"] / nop
        rows.append(dict(device=name, part=d["part"], b10d=d["b10d"], b10d_basis=d["b10d_basis"], nop=nop,
                         ops_basis=d["ops_basis"], mttfd_y=mttfd, mttfd_capped_y=min(mttfd, CAP_Y),
                         band=mttfd_band(min(mttfd, CAP_Y)), t10d_y=t10d, replace=t10d < MISSION_Y))
    expo = [m / EXPOSURE["day_min"] for m in EXPOSURE["lid_open_min"]]
    f_param = "F1" if expo[1] <= EXPOSURE["limit"] else "F2" if expo[0] > EXPOSURE["limit"] else "F1 or F2"
    plr_guard = {"F1": "d", "F2": "e", "F1 or F2": "d or e"}[f_param]
    # Per scenario: the DC of the lid's string (the lid, E-stop, key and bimetals on the G9SE), the DC of the tube's
    # string or strings, and whether the key's chain contacts open positively. With the tube off the G9SE, one guard
    # is left in the lid's string, so the guard table no longer applies; the E-stop, key and bimetals still share it
    # (the repo's reading: masking there is separately unquantified), so DC low is claimed, not medium. The same low is
    # claimed for a tube switch alone on its relay (with the bimetals, which never open in use).
    as_drawn = tr24119_max_dc(GUARDS, FREQUENT, MASKING_FORESEEABLE[0])
    scenarios = {
        "as drawn (PR 506: the lid and both tube switches in one string, all opened on every build)":
            (as_drawn, as_drawn, False, 0),
        "the first pass (the TR's table by contacts, without its footnote; the key taken as direct opening)":
            (tr24119_max_dc(SERIES_DEVICES, FREQUENT), tr24119_max_dc(SERIES_DEVICES, FREQUENT), True, 0),
        "one relay for the tube (the 08:37 fix), separate cables, a direct-opening NC key":
            (("low", 0.60), tr24119_max_dc(TUBE_SWITCHES, FREQUENT, MASKING_FORESEEABLE[0]), True, 1),
        "a relay for each tube switch, separate cables, a direct-opening NC key":
            (("low", 0.60), ("low", 0.60), True, TUBE_SWITCHES),
        "one switch for the tube (its halves captured so they come off in order), on a relay of its own; separate "
        "cables, a direct-opening NC key":
            (("low", 0.60), ("low", 0.60), True, 1),
    }
    laser_nop = 2560   # the laser's loops open with every guard or stop: about the devices' openings together
    laser_mttfd = LASER["b10d"] / (0.1 * laser_nop)
    sfs, by_scenario = [], {}
    for scen, ((dc_lid_band, _), (dc_tube_band, _), key_direct, extra_relays) in scenarios.items():
        by_scenario[scen] = []
        for sf, dev, plr, note, well_tried in (
                ("SF1 lid (the box's door) opened", "lid", plr_guard, "S2 P2, and F by the exposure test", True),
                ("SF2 beam tube opened", "beam tube", plr_guard, "as SF1", True),
                ("SF3 E-stop pressed", "E-stop", "d", "estimate: ISO 13850 leaves it to the risk assessment", True),
                ("SF4 key turned off", "key", "c", "estimate: key control (21 CFR 1040.10(f)(4)); for the LSO", False)):
            r = next(x for x in rows if x["device"] == dev)
            dc_band_s = dc_tube_band if dev == "beam tube" else dc_lid_band
            if dev == "key" and not key_direct:
                # NO contacts: no fault exclusion for a jammed operator (not direct opening, IEC 60947-5-1 Annex K),
                # so one fault defeats both channels: Category B, MTTFd counted at most medium
                cat, pl_in = "B", TABLE7[("B", "none")]["medium"]
            else:
                cat, pl_in = input_pl(dc_band_s, r["band"], True if dev == "key" else well_tried)
            relay = "Dold LG5925 (PL e)" if (dev == "beam tube" and extra_relays) else G9SE["part"]
            pl, low, n = combine([pl_in, G9SE["pl"], LASER["pl"]])
            plr_low = plr[0]
            by_scenario[scen].append(dict(sf=sf, device=dev, plr=plr, plr_note=note, input_cat=cat, dcavg=dc_band_s,
                                          mttfd_band=r["band"], pl_input=pl_in, relay=relay, pl_relay=G9SE["pl"],
                                          pl_laser=LASER["pl"], pl=pl, pl_low=low, n_low=n,
                                          meets_low_plr=PLS.index(pl) >= PLS.index(plr_low)))
    first = next(iter(scenarios))
    sfs = by_scenario[first]
    dc_band, dc = scenarios[first][0]
    # SF5, the bimetals: never operated in use, so a contact stuck closed is never found (DC none); two channels, but
    # without DC the structure counts as Category 1 at best (well-tried? not on ISO 13849-2's lists) or B
    sf5 = dict(sf="SF5 bimetal opens (stray beam heats the tube or the window ring)", device="bimetals",
               plr="not assigned", plr_note="a backstop behind the enclosure, the beam catch and ftctl's 60-65 C "
                                            "thermocouple trips; the LSO decides whether it is a safety function",
               input_cat="B (two channels, but DC none; Category B counts MTTFd at most medium)", dcavg="none",
               mttfd_band="medium (counted)", pl_input="b", pl_relay="e", pl_laser="d", pl="b", pl_low="b", n_low=1,
               meets_low_plr=None)
    sfs = sfs + [sf5]
    ccf = sum(p for _, p, ok, _ in CCF if ok)
    ccf_sep = ccf + 15
    ccf_solid = sum(p for i, p, ok, _ in CCF if ok and not i.startswith(("4 ", "5 ")))
    out = dict(method="ISO 13849-1:2015 simplified method (Tables 7 and 11, Annexes C, E, F); ISO/TR 24119 for the "
                      "series chain",
               assumptions=dict(year_days=YEAR_DAYS, mission_y=MISSION_Y, cap_y=CAP_Y, series_devices=SERIES_DEVICES,
                                guards=GUARDS, tube_switches=TUBE_SWITCHES, frequently_used=FREQUENT,
                                masking_foreseeable=MASKING_FORESEEABLE,
                                dc=dc, dc_band=dc_band),
               exposure=dict(EXPOSURE, share=[round(x, 3) for x in expo], f=f_param, plr_guards=plr_guard),
               devices=rows, relay=G9SE, laser=dict(LASER, nop_estimate=laser_nop, mttfd_y=round(laser_mttfd)),
               functions=sfs,
               scenarios={k: dict(dc_lid_string=v[0], dc_tube=v[1], key_direct_opening=v[2], extra_relays=v[3],
                                  extra_relays_usd=v[3] * DOLD["usd"], functions=by_scenario[k])
                          for k, v in scenarios.items()},
               extra_relay=DOLD,
               ccf=dict(items=[dict(item=i, points=p, claimed=ok, why=w) for i, p, ok, w in CCF], total=ccf,
                        with_separation=ccf_sep, solid_with_separation=ccf_solid + 15,
                        solid_without_separation=ccf_solid, needed=65),
               response_ms=dict(relay=15, laser=500, laser_one_channel_failed=1000,
                                basis="source: control/README.md §2.1 (Omron, IPG guide)"))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)

    print("| Device | Part | B10d | Operations a year (nop) | MTTFd, years | Counted | T10d, years |")
    print("|---|---|---:|---:|---:|---|---:|")
    for r in rows:
        print(f"| {r['device']} | {r['part']} | {r['b10d']:,.0f} | {r['nop']:,} | {r['mttfd_y']:,.0f} | "
              f"{r['mttfd_capped_y']:.0f} ({r['band']}) | {r['t10d_y']:,.0f} |")
    print()
    print(f"Exposure: lid open {expo[0]:.0%}-{expo[1]:.0%} of the day against 1/20: {f_param}, so the guards' PLr is "
          f"{plr_guard}")
    for scen in scenarios:
        s0 = scenarios[scen]
        print(f"\n{scen}: DCavg {s0[0][0]} (lid's string), {s0[1][0]} (tube); extra relays {s0[3]} "
              f"(${s0[3] * DOLD['usd']:,.0f})")
        print("| Safety function | PLr | Input devices | Safety relay | Laser's loops | PL | Meets the lower PLr |")
        print("|---|---|---|---|---|---|---|")
        for s in by_scenario[scen]:
            print(f"| {s['sf']} | {s['plr']} | {s['pl_input']} (Cat {s['input_cat']}, DCavg {s['dcavg']}, MTTFd "
                  f"{s['mttfd_band']}) | {s['pl_relay']} | {s['pl_laser']} | **{s['pl']}** | "
                  f"{'yes' if s['meets_low_plr'] else 'no'} |")
    print()
    print(f"CCF: {ccf} points as drawn ({ccf_sep} with the channels separated; {ccf_solid + 15} with separation and "
          f"without items 4 and 5); 65 needed")
    print(f"Laser's loops: MTTFd about {laser_mttfd:,.0f} y at B10d 1e7 and {laser_nop} openings a year")


if __name__ == "__main__":
    main()
