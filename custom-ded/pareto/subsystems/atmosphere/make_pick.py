"""Write pick.json from options.csv (run after build_options.py). Deterministic, no network."""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = {r["option_id"]: r for r in csv.DictReader(open(os.path.join(HERE, "options.csv")))}


def c(oid, k):
    return float(ROWS[oid][k])


def total(ids, k):
    return round(sum(c(i, k) for i in ids), 2)


FT = {"E-DIYBOX": 6500.0, "X-GAS": 700.0}  # fast track's expected costs (fast-track/options.csv)
PICK = ["E-DIYBOX", "X-GAS"]
RUNNER = ["E-GLOVEBOX", "X-GAS"]
PU = "https://www.pureairemonitoring.com/oxygen-analyzer-0-1000ppm/"
AII = "https://www.instrumart.com/products/46334/aii-gpr-1500-gb-gpr-2500-gb-oxygen-monitors"
MI = "https://www.instrumart.com/categories/6204"
UT = "https://www.physics.utah.edu/rooms-buildings/materials-supplies/gas-cylinder-order-form/"
MODEL = "custom-ded/pareto/subsystems/atmosphere/atmos.py -> out/atmos.json"

pick = {
    "subsystem": "atmosphere",
    "fast_track_assumption": {
        "rows": ["E-DIYBOX", "X-GAS"],
        "cost_expected": sum(FT.values()),
        "lead_weeks_expected": 3,
        "summary": ("0.38 m3 steel Class 1 chamber with a 100 L/min argon flow purge (E-DIYBOX $3,750/$6,500/$11,000, "
                    "estimate) plus regulators and flowmeters (X-GAS $300/$700/$1,500, estimate): 19 min to 500 ppm "
                    "well mixed, 25-40 min to NAB's 100 ppm, 1.0-1.2 size-300 cylinders a 4-hour day; glovebox with "
                    "purifier $23,529/$35,000/$60,000 (E-GLOVEBOX), stainless purge glovebox about $10,000, sealed "
                    "chamber about $11,500."),
    },
    "verdict": "partly confirmed",
    "verdict_why": ("The flow purge in CuDED-1's steel chamber still wins, and its physics holds (atmos.py: 19.1 min to "
                    "500 ppm and 24.3 min to 100 ppm well mixed, 34.8-53.0 min with poor mixing; 0.98-1.31 size-300 "
                    "cylinders a 4-hour day). Its cost does not: E-DIYBOX had no chamber ppm O2 analyzer (CuDED-1 "
                    "gates the laser on one, BOM G05) and the audited enclosure lines sum to $5,484 expected, so "
                    "E-DIYBOX is $11,230 expected, and X-GAS is $1,505 from live and audited prices. The glovebox "
                    "with purifier is confirmed near $30,000 (MTI VGB-6-LD $25,998 in the store's JSON); the "
                    "stainless purge glovebox ($13,390) is too small inside for CuDED-1's gantry."),
    "pick": {
        "rows": PICK,
        "cost_low": total(PICK, "cost_low"),
        "cost_expected": total(PICK, "cost_expected"),
        "cost_high": total(PICK, "cost_high"),
        "lead_weeks_expected": max(c(i, "lead_weeks_expected") for i in PICK),
        "why": ("Flow purge in the welded steel chamber, with an in-situ zirconia ppm analyzer (Q-O2ZR, PureAire "
                "99097, in stock, counted inside E-DIYBOX) and a sealed, purged carrier path. Once the chamber is "
                "at or under 100 ppm the pool sees about 8 ppm O2 (77 ppm if the carrier path is left open) in "
                "every inert option, so a purifier or glovebox buys argon and purge time, not a cleaner pool."),
    },
    "runner_up": {
        "rows": RUNNER,
        "cost_expected": total(RUNNER, "cost_expected"),
        "why": ("A commercial glovebox with purifier (MTI VGB-6-LD class): least argon (4.5-6.2 std m3 a day against "
                "8.4-11.3) and under 10 ppm in the box, but about $18,500 more, about 5 weeks longer, plates limited "
                "to about 250 mm by the 360 mm antechamber, a glass front to cover for Class 1, and the chamber CAD "
                "redone. It wins if pure Cu (under 10 ppm) becomes a requirement (decision 6)."),
    },
    "delta_vs_fast_track_expected_usd": round(total(PICK, "cost_expected") - sum(FT.values()), 2),
    "replaces_fast_track_rows": {k: k for k in ["E-DIYBOX", "E-DIYCHAMBER", "E-SSGLOVEBOX", "E-GLOVEBOX", "X-GAS"]},
    "adds_rows": [],
    "bom_changes": [
        {"line": "G05", "action": "replace", "subsystem": "Gas",
         "change": ("Chamber O2 analyzer: PureAire 99097 zirconia (0-1000 ppm, diffusion sensor on a KF fitting, "
                    "4-20 mA and two alarm relays to gate the laser, in stock) in place of the Alibaba JK-210T "
                    "(outputs and argon background unconfirmed, 'Delivery by Mar 17')"),
         "old": "$350 / $3,666 / $5,395 (Brotie / JK-210T / PureAire)",
         "new": "$2,500 / $5,260 / $8,249 (AII GPR-1500 GB / PureAire 99097 / Michell XZR401)",
         "source": (f"{PU} ($5,260, In stock, read 2026-12-17 04:38 UTC); {AII} (from $2,500, ships in 4-6 weeks, "
                    f"read 2026-12-17 04:22 UTC); {MI} (Michell XZR401 from $8,249, read 2026-12-17 04:15 UTC)"),
         "new_ext_low_usd": 2500.0, "new_ext_price_usd": 5260.0, "new_ext_high_usd": 8249.0},
        {"line": "G06", "action": "replace", "subsystem": "Gas",
         "change": ("O2 sample pump and lines: none in the expected case, since the zirconia sensor diffuses in the "
                    "chamber through a KF fitting; keep the high for a sample-draw analyzer (the Michell high of G05)"),
         "old": "$0 / $150 / $800 (estimate)",
         "new": "$0 / $0 / $800 (estimate for the high)",
         "source": f"{PU} ('mounts directly into the process chamber with the use of a KF-type vacuum fitting', "
                   "'Diffusion Oxygen Monitor', read 2026-12-17 04:38 UTC)",
         "new_ext_low_usd": 0.0, "new_ext_price_usd": 0.0, "new_ext_high_usd": 800.0},
        {"line": "G09", "action": "replace", "subsystem": "Gas",
         "change": ("Carrier path sealed and purged: PTFE (or stainless) carrier lines in place of PU, and an argon "
                    "purge valve on the powder hopper, so the carrier brings about 20 ppm O2 instead of about 430 ppm"),
         "old": "$150 / $250 / $400 (estimate)",
         "new": "$200 / $400 / $700 (estimate)",
         "source": (f"{MODEL} (pool O2 at a 100 ppm chamber: 8.4 ppm sealed carrier path, 76.7 ppm open; the open "
                    "value from Keller 2023's in-chamber data in custom-ded/sim/stream-gas/README.md); prices estimate"),
         "new_ext_low_usd": 200.0, "new_ext_price_usd": 400.0, "new_ext_high_usd": 700.0},
        {"line": "P01", "action": "replace", "subsystem": "First month",
         "change": ("Argon price basis for the expected: Utah's in-state stockroom list ($10.04 a std m3) in place of "
                    "Washington's state contract with rent and delivery ($3.34); usage stays 10 fills (96 std m3), which "
                    "the model puts at 84-113 std m3 for 10 four-hour days"),
         "old": "$170.80 / $320.40 / $3,600",
         "new": "$170.80 / $963.84 / $3,600",
         "source": (f"{UT} (Airgas AR 200 industrial $71.07 for 7.08 std m3, read 2026-12-17 04:21 UTC); "
                    "https://apps.des.wa.gov/contracting/Airgas_Price.xlsx (read 2026-12-17 04:14 UTC); "
                    f"{MODEL}"),
         "new_ext_low_usd": 170.8, "new_ext_price_usd": 963.84, "new_ext_high_usd": 3600.0},
    ],
    "open_questions": [
        "Sterling: what does BYU pay for argon, and from whom (size-300 cylinder delivered to CB 154)? The expected "
        "cost a build day is $32-38 at Washington's contract and $85-113 at Utah's stockroom list.",
        "Sterling: does pure Cu (under 10 ppm O2) become a requirement (decision 6)? That flips the pick to the "
        "glovebox with purifier.",
        "Sterling: will build plates over about 250 mm ever be needed? A glovebox's 360 mm antechamber limits them.",
        "EHS: two size-300 cylinders on a manifold in CB 154 leave 19.1 % O2 if both are released "
        "(custom-ded/safety/out/gas_fume.md), so the room O2 monitor (S08) is a gate; a 180 L liquid cylinder "
        "(12.3 %) would need to stay outside the room.",
        "Facilities: the 100 L/min purge vent through the HEPA housing (G07) into the building exhaust (FW-EXHAUST).",
        "Head and powder study: can the hopper be purged (or vacuum-backfilled) with argon before a build, and are "
        "the carrier lines PTFE? The pool O2 is set by the carrier path once the chamber is at 100 ppm.",
        "CAD reconstructions: a diffuser (E09) that keeps the dead zone under about 15 % of the chamber; the purge "
        "to 100 ppm takes 24 min well mixed and 53 min with a 15 % dead zone.",
        "Build plan: budget 25-55 min of purge after every door opening, or add glove ports (S10) for work "
        "between layers.",
    ],
}

with open(os.path.join(HERE, "pick.json"), "w") as f:
    json.dump(pick, f, indent=1)
    f.write("\n")
print("pick", pick["pick"]["cost_low"], pick["pick"]["cost_expected"], pick["pick"]["cost_high"],
      "delta", pick["delta_vs_fast_track_expected_usd"], "runner", pick["runner_up"]["cost_expected"])
