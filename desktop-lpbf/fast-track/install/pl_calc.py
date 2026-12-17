"""FT-1's laser interlock chain: ISO 13849-1 performance level of each safety function (issue 494).

Writes out/pl.json and prints the tables in safety-pl.md. The method is ISO 13849-1's simplified one (2015 numbering):

- each input device's MTTFd from its B10d and how often it is operated (Annex C: MTTFd = B10d / (0.1 nop)), capped at
  100 years for a Category 3 channel; T10d = B10d / nop is how long it may stay in service;
- the input subsystem's PL from its category, DCavg and MTTFd (Table 7);
- the subsystems in series (input devices, the safety relay, the laser's own interlock) combined by their PLs alone
  (Table 11: the lowest PL, lowered one step if more than three subsystems share it), because neither Omron's nor
  IPG's PFHd is in the repo;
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
    "beam tube": dict(part="Omron D4NS-2CF + D4DS-K1", b10d=2.0e6, b10d_basis="as the lid",
                      ops_day=1, ops_extra=12, ops_basis="estimate: the proof test, plus a dozen services a year"),
    "E-stop": dict(part="IDEC XW1E-BV403M-R (3 NC direct opening)", b10d=1.0e5,
                   b10d_basis="standard: Table C.1, emergency stop device; IDEC's own B10d not found",
                   ops_day=1, ops_extra=50, ops_basis="estimate: the proof test, plus 50 real stops a year"),
    "key": dict(part="key switch, 3 NO (io-list S-11; part to choose)", b10d=1.0e5,
                b10d_basis="estimate: no Table C.1 row for key switches; taken as the E-stop's",
                ops_day=2 + 1, ops_extra=0, ops_basis="estimate: on and off once a build day, plus the proof test"),
}

# The safety relay and the laser: certified or stated subsystems
G9SE = dict(part="Omron G9SE-201", pl="e", cat=4,
            basis="source: Omron's instruction sheet (EN ISO 13849-1:2015 PL e, Category 4; IEC/EN 62061 SIL 3); "
                  "its PFHd is not on the sheet")
LASER = dict(part="IPG YLR-400-SM-EOS interlock loops (24-pin 1-4 and 2-3)", pl="d", cat=3,
             basis="source: IPG's YLR guide, pp. 43-44, as recorded in control/io-list.csv L-02 (ISO 13849-1 "
                   "Category 3, PL d); its PFHd is not in the repo (asked as CTL-OUT-IPG)")

# DC of the input devices: the G9SE compares its two channels at every operation of a device and latches on a
# mismatch (Table E.1, cross monitoring without a dynamic test: 0-99 % depending on how often the signal changes).
# The devices share one channel pair in series, so ISO/TR 24119's fault masking caps it.
SERIES_DEVICES = 6       # per channel: E-stop, lid, beam tube, key, two bimetals (io-list S-02)
FREQUENT = 0             # devices operated more than once an hour (the lid: about 4 a build day)


def tr24119_max_dc(n_series, n_frequent):
    """ISO/TR 24119's simplified table as secondary sources quote it (unverified against the TR):
    0 frequently used: 2-4 devices medium (90 %), 5-30 low (60 %), over 30 none; any frequently used device:
    low at best, and none when fault masking is foreseeable in normal use."""
    if n_frequent == 0:
        if n_series <= 4:
            return "medium", 0.90
        if n_series <= 30:
            return "low", 0.60
        return "none", 0.0
    return ("low", 0.60) if n_series <= 4 else ("none", 0.0)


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
    """Table 11: the lowest PL of subsystems in series, one step lower if more than three share it."""
    low = min(pls, key=PLS.index)
    n = sum(1 for p in pls if p == low)
    if n > 3 and low != "a":
        return PLS[PLS.index(low) - 1], low, n
    return low, low, n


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
    dc_band, dc = tr24119_max_dc(SERIES_DEVICES, FREQUENT)
    sfs = []
    for sf, dev, plr, note in (
            ("SF1 lid (the box's door) opened", "lid", "d", "PLr: S2 F1 P2 (the repo's risk-graph estimate)"),
            ("SF2 beam tube opened", "beam tube", "d", "as SF1"),
            ("SF3 E-stop pressed", "E-stop", "d", "estimate: as SF1 (ISO 13850 leaves it to the risk assessment)"),
            ("SF4 key turned off", "key", "c", "estimate: key control (21 CFR 1040.10(f)(4)); the lid and tube "
                                               "functions guard access, so S2 F1 P1")):
        r = next(x for x in rows if x["device"] == dev)
        pl_in = TABLE7[("3", dc_band)][r["band"]]
        pl, low, n = combine([pl_in, G9SE["pl"], LASER["pl"]])
        sfs.append(dict(sf=sf, device=dev, plr=plr, plr_note=note, input_cat=3, dcavg=dc_band, mttfd_band=r["band"],
                        pl_input=pl_in, pl_relay=G9SE["pl"], pl_laser=LASER["pl"], pl=pl, pl_low=low, n_low=n,
                        meets=PLS.index(pl) >= PLS.index(plr)))
    # SF5, the bimetals: never operated in use, so a contact stuck closed is never found (DC none); two channels, but
    # without DC the structure counts as Category 1 at best (well-tried? not on ISO 13849-2's lists) or B
    sf5 = dict(sf="SF5 bimetal opens (stray beam heats the tube or the window ring)", device="bimetals",
               plr="not assigned", plr_note="a backstop behind the enclosure, the beam catch and ftctl's 60-65 C "
                                            "thermocouple trips; the LSO decides whether it is a safety function",
               input_cat="B (two channels, but DC none)", dcavg="none", mttfd_band="high (estimate)",
               pl_input="b", pl_relay="e", pl_laser="d", pl="b", pl_low="b", n_low=1, meets=None)
    sfs.append(sf5)
    ccf = sum(p for _, p, ok, _ in CCF if ok)
    ccf_sep = ccf + 15
    out = dict(method="ISO 13849-1:2015 simplified method (Tables 7 and 11, Annexes C, E, F); ISO/TR 24119 for the "
                      "series chain",
               assumptions=dict(year_days=YEAR_DAYS, mission_y=MISSION_Y, cap_y=CAP_Y, series_devices=SERIES_DEVICES,
                                frequently_used=FREQUENT, dc=dc, dc_band=dc_band),
               devices=rows, relay=G9SE, laser=LASER, functions=sfs,
               ccf=dict(items=[dict(item=i, points=p, claimed=ok, why=w) for i, p, ok, w in CCF], total=ccf,
                        with_separation=ccf_sep, needed=65),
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
    print("| Safety function | PLr | Input devices (Cat 3) | Safety relay | Laser's loops | PL | Meets PLr |")
    print("|---|---|---|---|---|---|---|")
    for s in sfs:
        print(f"| {s['sf']} | {s['plr']} | {s['pl_input']} (DCavg {s['dcavg']}, MTTFd {s['mttfd_band']}) | "
              f"{s['pl_relay']} | {s['pl_laser']} | **{s['pl']}** | "
              f"{'-' if s['meets'] is None else 'yes' if s['meets'] else 'no'} |")
    print()
    print(f"CCF: {ccf} points as drawn ({ccf_sep} with the channels separated); 65 needed")
    print(f"DC: {dc_band} ({dc:.0%}) by ISO/TR 24119 for {SERIES_DEVICES} devices in series, {FREQUENT} used "
          "more than once an hour")


if __name__ == "__main__":
    main()
