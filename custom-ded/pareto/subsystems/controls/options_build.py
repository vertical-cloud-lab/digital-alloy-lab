"""Build options.csv for the CuDED-1 controls and interlocks study (issue 522) from priced parts.

Every part below carries its price (low, expected, high), where it was read and when, or the word "estimate".
Each option is a list of (part, quantity); its cost is the sum, so every total in options.csv can be traced to a read.
Reads made this session are logged one per row in reads.csv; reused reads keep their original date.

    python3 options_build.py   -> options.csv (< 1 s, standard library only)
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
T = "2026-12-17"

# ---------------------------------------------------------------------------------------------------------------
# Parts: key -> (low, expected, high, label, source text, read_utc, status)
# ---------------------------------------------------------------------------------------------------------------
MESA = "http://store.mesanet.com/index.php?route=product/product&product_id="
DK = "https://www.digikey.com/en/products/result?keywords="
AD = "https://www.automationdirect.com/pn/"
TH = "https://www.thorlabs.com/thorproduct.cfm?partnumber="
P = {
    # controllers and I/O
    "7i96s": (149.00, 149.00, 219.00, "Mesa 7I96S (5 step/dir, 11 in, 6 out, isolated 0-10 V)",
              MESA + "374 (7I96S US$149.00, 'Availability: Out Of Stock', 04:15 UTC); high: the 7I76EU class", T + " 04:15 UTC", "listing"),
    "7i84u": (79.00, 79.00, 250.00, "Mesa 7I84U (32 in, 16 out, smart serial)",
              MESA + "410 (7I84U US$79.00, 'Availability: Out Of Stock', 04:15 UTC); high: bom_audited.csv C02", T + " 04:15 UTC", "listing"),
    "7i76eu": (219.00, 219.00, 219.00, "Mesa 7I76EU (5 step/dir, 32 in, 16 out, isolated 0-10 V, RS-485)",
               MESA + "399 (7I76EU US$219.00, 'Availability: 51', 04:29 UTC)", T + " 04:29 UTC", "listing"),
    "mesa_ship": (15.00, 25.00, 40.00, "Mesa shipping (estimate)", "estimate", "", "estimate"),
    "pc": (200.00, 299.99, 600.00, "N100 mini PC (GMKtec NucBox G3, 8 GB, 256 GB)",
           "https://www.gmktec.com/products/nucbox-g3-most-cost-effective-mini-pc-with-intel-n100-processor ($299.99, available; audit 2026-12-17 00:16 UTC, custom-ded/design/audit/bom_audited.csv C03); low: Raspberry Pi 5 per C03",
           "2026-12-17 00:16 UTC", "listing (audit)"),
    "pwm010": (10.00, 10.00, 20.00, "PWM-to-0-10 V converter", "estimate (bom_audited.csv C04; RobotShop showed a Cloudflare check on 2026-12-17)", "", "estimate"),
    "modbus_ao": (40.00, 80.00, 150.00, "Modbus RTU 4-channel 0-10 V output module on the RS-485 port", "estimate", "", "estimate"),
    "psu24": (40.00, 59.66, 80.00, "Mean Well NDR-240-24",
              "https://www.trcelectronics.com/View/Mean-Well/NDR-240-24.shtml ($59.66, 228 in stock; audit 2026-12-16 22:55 UTC, bom_audited.csv C05)",
              "2026-12-16 22:55 UTC", "listing (audit)"),
    "cabinet": (200.00, 563.00, 600.00, "AutomationDirect SCE-24H2408LP + SCE-24P24 cabinet",
                "https://www.automationdirect.com/pn/SCE-24H2408LP ($472.00 + $91.00 subpanel; audit 2026-12-17 00:02 UTC, bom_audited.csv C06)",
                "2026-12-17 00:02 UTC", "listing (audit)"),
    "c07": (500.00, 750.00, 1200.00, "Disconnect, breakers, contactor, filter, DIN rail, terminals, wire (lump)", "estimate (bom_audited.csv C07)", "", "estimate"),
    "duet6xd": (242.99, 242.99, 242.99, "Duet 3 Mainboard 6XD v1.02",
                "https://www.filastruder.com/products/duet-3-mainboard-6xd-no-stepper-drivers.js ($242.99, available, 04:16 UTC)", T + " 04:16 UTC", "listing"),
    "duet3hc": (194.99, 194.99, 194.99, "Duet 3 Expansion 3HC (more I/O)",
                "https://www.filastruder.com/products/duet-3-expansion-board.js ($194.99, available, 04:16 UTC)", T + " 04:16 UTC", "listing"),
    "octopus": (72.39, 72.39, 72.39, "BIGTREETECH Octopus Pro (Klipper MCU)",
                "https://biqu.equipment/search/suggest.json?q=octopus%20pro ($72.39, available, 04:16 UTC)", T + " 04:16 UTC", "listing"),
    "pi5": (120.00, 200.00, 200.00, "Raspberry Pi 5 8 GB host (Klipper)",
            "bom_audited.csv C03 note: Raspberry Pi 5 8 GB $200 (Adafruit 5813, read 2026-12-16 21:24 UTC); low estimate", "2026-12-16 21:24 UTC", "listing (audit); estimate (low)"),
    "slb": (165.00, 165.00, 165.00, "Sienci SuperLongBoard (grblHAL)",
            "https://sienci.com/product/slb/ ($165.00 USD, InStock, 04:16 UTC)", T + " 04:16 UTC", "listing"),
    "lvlshift": (50.00, 75.00, 150.00, "24 V input conditioning (opto boards) for 3.3/5 V controller inputs", "estimate", "", "estimate"),
    "click_set": (1196.00, 1256.00, 1396.00, "AutomationDirect CLICK PLUS I/O node (CPU, analog, DC in, relay out, supply, ZIPLinks)",
                  "https://www.automationdirect.com/pn/C2-03CPU-2 (CPU $283.00, 133 available, 04:18 UTC via the lab Pi); the set as priced by PR 294 (be8d2944 desktop-lpbf/pareto/controls/options.csv CTL-IO-CLICK, 2026-12-12)",
                  T + " 04:18 UTC", "listing (CPU); listing (set, 2026-12-12)"),
    "s71200": (591.00, 931.25, 931.25, "Siemens S7-1200 CPU 1214C DC/DC/DC (6ES7214-1AG40-0XB0)",
               "https://www.steinerelectric.com/Product/SIMATIC-6ES7214-1AG40-0XB0-CPU-Module20-4-28-8-VDC2-A14-Inputs10-Outputs-821939 ('Your Cost: $931.25/ea', 'Currently Out of Stock', 04:34 UTC via the lab Pi); low: Industrial Automation Co. $591.00 (search snippet, 04:34 UTC)",
               T + " 04:34 UTC", "listing"),
    "s7_aq": (250.00, 350.00, 500.00, "S7-1200 analog output module (SM 1232 class)", "estimate", "", "estimate"),
    "tia": (500.00, 800.00, 1200.00, "TIA Portal STEP 7 Basic license", "estimate (Siemens' mall hides prices)", "", "estimate"),
    "beckhoff": (3000.00, 5000.00, 8000.00, "Beckhoff CX embedded PC, EtherCAT I/O and stepper terminals, TwinCAT NC I license", "estimate (quote only; no public US prices)", "", "quote only; estimate"),
    # safety logic
    "g9se201": (275.29, 275.29, 450.00, "Omron G9SE-201 (2 safety outputs)",
                DK + "G9SE-201 ($275.29, In-Stock 215, maker lead 17 weeks, release time 15 ms; 04:20 UTC via the lab Pi)", T + " 04:20 UTC", "listing"),
    "g9se401": (401.56, 401.56, 401.56, "Omron G9SE-401 (4 safety outputs)",
                DK + "G9SE-401 ($401.56, In-Stock 407, maker lead 9 weeks, release time 15 ms; 04:20 UTC via the lab Pi)", T + " 04:20 UTC", "listing"),
    "lg5925": (143.00, 143.00, 143.00, "Dold LG5925-48-61-24 (3 safety outputs)",
               AD + "LG5925-48-61-24 ($143.00, 314 available; 04:30 UTC via the lab Pi)", T + " 04:30 UTC", "listing"),
    "sc10": (628.00, 628.00, 628.00, "Banner SC10-2roe (10 inputs, two 3-contact relay outputs, Cat 4 PL e)",
             DK + "SC10-2ROE ($628.00, In-Stock 397, maker lead 4 weeks; 04:20 UTC via the lab Pi)", T + " 04:20 UTC", "listing"),
    "g9sp": (871.57, 871.57, 871.57, "Omron G9SP-N10S safety controller",
             DK + "G9SP-N10S ($871.57, search result; 04:22 UTC via the lab Pi)", T + " 04:22 UTC", "listing"),
    "g9sp_sw": (100.00, 250.00, 500.00, "G9SP configurator software", "estimate", "", "estimate"),
    "ab440c": (827.00, 2018.12, 2151.00, "Allen-Bradley 440C-CR30-22BBB",
               "https://www.northcoast.com/product/detail/1017557/allen-bradley-rockwell-440c-cr30-22bbb ($2,018.12/ea, 'contact sales for lead times'; 04:27 UTC via the lab Pi); low iQ Electro $827.00 and high Industrial Automation Co. $2,151.00 (search snippets, 04:27 UTC)",
               T + " 04:27 UTC", "listing; search snippets (low, high)"),
    "pnozm": (871.91, 1002.70, 1100.00, "Pilz PNOZ m B0 (772100) with 15 % duty (estimate)",
              "https://tameson.com/products/pilz-pnoz-m-b0-safety-controller-base-module-772100.js ($871.91 USD, available, 04:27 UTC; ships from the Netherlands, 15 % US duty assumed, estimate)",
              T + " 04:27 UTC", "listing; estimate (duty)"),
    "pnoz_sw": (200.00, 500.00, 900.00, "PNOZmulti Configurator license", "estimate", "", "estimate"),
    "s7f": (3000.00, 4500.00, 7000.00, "Siemens S7-1200 F (CPU 1214FC, F-DI, F-DQ) with STEP 7 Safety license", "estimate (Galco showed a Cloudflare check, 04:33 UTC)", "", "estimate"),
    # interlock devices
    "d4ns": (96.91, 96.91, 96.91, "Omron D4NS-2CF tongue switch (2 NC + 1 NO)",
             DK + "D4NS-2CF ($96.91, search result; 04:22 UTC via the lab Pi)", T + " 04:22 UTC", "listing"),
    "d4ns_key": (10.00, 15.00, 25.00, "D4NS actuator key", "estimate", "", "estimate"),
    "inch3": (61.00, 61.00, 61.00, "IDEM INCH-3-223001 tongue switch + 140180 key",
              AD + "INCH-3-223001 ($48.00, 14 available; key 140180 $13.00, 167 available; 04:30 UTC via the lab Pi)", T + " 04:30 UTC", "listing"),
    "bpz": (192.00, 192.00, 192.00, "IDEM BPZ-U-410101 RFID coded switch set, OSSD (Cat 4 PL e in series)",
            AD + "BPZ-U-410101 ($192.00, 18 available; 04:31 UTC via the lab Pi); spec: https://cdn.automationdirect.com/static/specs/idemzbarrel.pdf (MTTFd 771 years, response 60 ms actuator removed, 20 ms input off)",
            T + " 04:31 UTC", "listing"),
    "d4sl": (455.47, 455.47, 455.47, "Omron D4SL-N4QFA-D guard-locking switch, power to unlock",
             DK + "D4SL-N4QFA-D ($455.47, search result, 'INTERLOCK SOLENOID RELEASE'; 04:22 UTC via the lab Pi)", T + " 04:22 UTC", "listing"),
    "estop": (17.50, 91.51, 91.51, "E-stop (Schneider XB5AS8442; low AutomationDirect GCX1131)",
              "https://www.digikey.com/en/products/result?keywords=XB5AS8442 ($91.51; bom_audited.csv S03, 2026-12-16 21:33 UTC); low https://www.automationdirect.com/pn/GCX1131 ($17.50, 2026-12-16 21:34 UTC)",
              "2026-12-16 21:33 UTC", "listing (audit)"),
    "keysw": (40.00, 80.00, 150.00, "Key switch and 'laser on' indicators", "estimate (bom_audited.csv S04)", "", "estimate"),
    "resetlamp": (30.00, 50.00, 100.00, "Reset button and emission lamp", "estimate", "", "estimate"),
    "contactor": (128.43, 128.43, 180.00, "Schneider LC1D09BD contactor with mirror contact (24 V DC coil)",
                  "PR 294 (be8d2944 desktop-lpbf/pareto/controls/README.md: $128.43, 264 at Digi-Key, 2026-12-11); re-read 04:26 UTC: " + DK + "LC1D09BD (page shows 9 A AC-3, release 24 ms, maker lead 5 weeks; price box not captured); high: an LC1D18-class contactor for the laser's 4 kW input (estimate)",
                  "2026-12-11", "listing (PR 294); estimate (high)"),
    # back-reflection monitor
    "pda20cs2": (676.21, 676.21, 676.21, "Thorlabs PDA20CS2 InGaAs amplified detector, 11 MHz",
                 TH + "PDA20CS2 ($676.21, Available Today; 04:33 UTC via the lab Pi)", T + " 04:33 UTC", "listing"),
    "fga21": (283.44, 283.44, 283.44, "Thorlabs FGA21 InGaAs photodiode, 25 ns rise",
              TH + "FGA21 ($283.44, Available Today; 04:35 UTC via the lab Pi)", T + " 04:35 UTC", "listing"),
    "filter1080": (100.00, 150.00, 250.00, "1080 nm bandpass filter, 10-25 nm FWHM", "estimate (Thorlabs FB1080-10 page does not exist, 04:33 UTC)", "", "estimate"),
    "cmp_board": (50.00, 100.00, 200.00, "Comparator, latch and 24 V output stage, made at BYU", "estimate", "", "estimate"),
    "tia_board": (40.00, 80.00, 150.00, "Transimpedance amplifier for the bare photodiode, made at BYU", "estimate", "", "estimate"),
    "pd_mount": (50.00, 75.00, 150.00, "Photodiode mount and pick-off on the head", "estimate", "", "estimate"),
    # rest of the Class 1 kit (S-LASER)
    "window": (150.00, 219.00, 1200.00, "LSI P5P21 window 12 x 12 in. (OD 7+ at 1,080 nm per its spec)",
               "https://lasersafety.com/product/p5p21-window/ ($219, in stock; audit 2026-12-16 22:55 UTC, bom_audited.csv S06)", "2026-12-16 22:55 UTC", "listing (audit)"),
    "sign": (301.35, 466.07, 466.07, "Thorlabs LSS10 lightbox + LSS10D4 sign (low Lasermet Slim Jim)",
             TH + "LSS10 ($436.15, Available Today; 04:33 UTC via the lab Pi); LSS10D4 $29.92 (PR 294 day0/safety-equipment.md, 2026-12-12); low: Lasermet Slim Jim $301.35 (bom_audited.csv S05, 2026-12-16)",
             T + " 04:33 UTC", "listing"),
    "eyewear4": (869.88, 869.88, 869.88, "Thorlabs LG1 eyewear, 4 pairs",
                 TH + "LG1 ($217.47 a pair, Available Today; 04:33 UTC via the lab Pi)", T + " 04:33 UTC", "listing"),
    "dump": (1058.00, 1058.00, 2744.00, "Ophir BDFL1500A beam dump (high: BD5000W water-cooled)",
             "PR 294 (be8d2944 desktop-lpbf/fast-track/day0/safety-equipment.md: BDFL1500A-BB-65 $1,058, BD5000W-BB-50 $2,744, read 2026-12-12)", "2026-12-12", "listing (PR 294)"),
    "thermal": (200.00, 350.00, 500.00, "67L075 NC thermostats on the skin and beam path", "custom-ded/safety/controls-cost.csv LZ-11 (under $500, PR 294); estimate", "", "estimate"),
    "o2room": (703.50, 703.50, 2405.00, "Room O2 monitor with relay (Macurco OX-6) + horn and strobe",
               "custom-ded/design/audit/bom_audited.csv S08 ($553.50 OX-6 read by PR 294 2026-11-27 + $150 horn and strobe, estimate; Kele showed a Cloudflare check 2026-12-16); high: PureAire 99016 $2,255 + $150",
               "2026-11-27", "listing (PR 294); estimate (horn)"),
    "brackets": (134.00, 134.00, 134.00, "Uline H-10677 cylinder brackets (2)", "custom-ded/safety/controls-cost.csv GS-02 (PR 294)", "2026-12-12", "listing (PR 294)"),
    "masks": (200.00, 350.00, 500.00, "P100 half masks and filters", "custom-ded/safety/controls-cost.csv PW-04 (PR 294, under $500); estimate", "", "estimate"),
}


def cost(parts):
    lo = sum(P[k][0] * q for k, q in parts)
    ex = sum(P[k][1] * q for k, q in parts)
    hi = sum(P[k][2] * q for k, q in parts)
    return round(lo, 2), round(ex, 2), round(hi, 2)


def sources(parts):
    seen, out = set(), []
    for k, _ in parts:
        if k in seen:
            continue
        seen.add(k)
        src = P[k][4]
        out.append(src if src.startswith(("http", "PR", "custom-ded", "bom_", "estimate")) else src)
    return "; ".join(out)


def status(parts):
    """The brief's vocabulary: listing, listing (via lab Pi), quote only, estimate, and their combinations."""
    est = any("estimate" in P[k][6] or "quote" in P[k][6] for k, _ in parts)
    quote = any("quote" in P[k][6] for k, _ in parts)
    lst = [k for k, _ in parts if "listing" in P[k][6]]
    pi = any("via the lab Pi" in P[k][4] for k in lst)
    s = ("listing (via lab Pi)" if pi else "listing") if lst else ""
    if quote:
        s = (s + " + " if s else "") + "quote only"
    if est:
        s = (s + " + " if s else "") + "estimate"
    return s


def read_utc(parts):
    live = sorted({P[k][5] for k, _ in parts if P[k][5].startswith(T + " ")})
    return live[-1] if live else max((P[k][5] for k, _ in parts if P[k][5]), default="estimate")


# ---------------------------------------------------------------------------------------------------------------
# Parts lists shared by several options
# ---------------------------------------------------------------------------------------------------------------
CAB = [("psu24", 1), ("cabinet", 1), ("c07", 1)]                       # C05, C06, C07
LCNC_ASDESIGNED = [("7i96s", 1), ("7i84u", 1), ("mesa_ship", 1), ("pc", 1), ("pwm010", 4)] + CAB
LCNC_7I76EU = [("7i76eu", 1), ("mesa_ship", 1), ("pc", 1), ("pwm010", 4)] + CAB
CHAIN_STD = [("estop", 2), ("keysw", 1), ("resetlamp", 1)]
BR_PDA = [("pda20cs2", 1), ("filter1080", 1), ("cmp_board", 1), ("pd_mount", 1)]
BR_FGA = [("fga21", 1), ("tia_board", 1), ("filter1080", 1), ("cmp_board", 1), ("pd_mount", 1)]
KIT_REST = [("window", 1), ("sign", 1), ("eyewear4", 1), ("dump", 1), ("thermal", 1), ("o2room", 1), ("brackets", 1), ("masks", 1)]

ILK = {
    # id: (label, parts, metrics, build hours (low, exp, high), lead weeks, notes)
    "S-ILK-ASDESIGNED": (
        "Laser chain as designed: two G9SE-201 (laser; e-stop and drives), two D4NS tongue switches in one series string, one laser contactor, laser loop",
        [("g9se201", 2), ("d4ns", 2), ("d4ns_key", 2), ("contactor", 1)] + CHAIN_STD,
        dict(pl="c", pl_input="d", pl_logic="e", pl_output="c", cat_input=3, dc_input="medium", mttfd_input="high",
             cat_output=1, outputs_used="2 of 2", en_mod_cut_by_safety_output=False, guard_locking=False,
             masking="series string: ISO/TR 24119 Medium at best", trip_ms=25, trip_ms_range=[15, 35],
             trip_path="tongue switch -> G9SE-201 release 15 ms -> Raycus interlock loop ('immediately', not quantified)"),
        (12, 15, 24), (0.4, 1, 2),
        "PL c credited: the Raycus loop (one 5 V 20 mA passive loop, not latched) has no rating, so only the single contactor counts as an output channel (Cat 1); PL d if Raycus rates its loop. G9SE-201 has no spare safety output for a second contactor or for LASER EN and MOD. Non-locking switches: the safety study asks for guard locking."),
    "S-ILK-G9SE401-2K": (
        "G9SE-401 for the laser chain (two series contactors with mirror contacts in the feedback loop, the laser loop, the 24 V of LASER EN and MOD) + G9SE-201 for drives; D4NS switches as designed",
        [("g9se401", 1), ("g9se201", 1), ("d4ns", 2), ("d4ns_key", 2), ("contactor", 2)] + CHAIN_STD,
        dict(pl="d", pl_input="d", pl_logic="e", pl_output="d", cat_input=3, dc_input="medium", mttfd_input="high",
             cat_output=3, outputs_used="4 of 4", en_mod_cut_by_safety_output=True, guard_locking=False,
             masking="series string: ISO/TR 24119 Medium at best", trip_ms=20, trip_ms_range=[15, 30],
             trip_path="tongue switch -> G9SE-401 release 15 ms -> MOD and EN low (Raycus modulates to 50 kHz) and loop open"),
        (16, 20, 30), (0.4, 1, 2),
        "The smallest change to the design that reaches PL d (IFA method, estimate). Still non-locking."),
    "S-ILK-LG5925-2K": (
        "Dold LG5925 (3 safety outputs) for the laser chain: two contactors, the laser loop with EN and MOD; G9SE-201 for drives; IDEM INCH tongue switches",
        [("lg5925", 1), ("g9se201", 1), ("inch3", 2), ("contactor", 2)] + CHAIN_STD,
        dict(pl="d", pl_input="d", pl_logic="e", pl_output="d", cat_input=3, dc_input="medium", mttfd_input="high",
             cat_output=3, outputs_used="3 of 3", en_mod_cut_by_safety_output=True, guard_locking=False,
             masking="series string: ISO/TR 24119 Medium at best", trip_ms=25, trip_ms_range=[15, 45],
             trip_path="tongue switch -> LG5925 release (not read; estimate 10-40 ms) -> MOD and EN low and loop open"),
        (16, 20, 30), (0.3, 0.5, 1),
        "PR 294's LPBF pick, adapted; the third output carries the loop and the EN/MOD supply together. LG5925 release time not read (estimate)."),
    "S-ILK-LG5925-LOCK": (
        "As S-ILK-LG5925-2K with an Omron D4SL-N guard-locking switch (power to unlock) in place of one tongue switch; LinuxCNC releases the lock only with emission off",
        [("lg5925", 1), ("g9se201", 1), ("d4sl", 1), ("inch3", 1), ("contactor", 2)] + CHAIN_STD,
        dict(pl="d", pl_input="d", pl_logic="e", pl_output="d", cat_input=3, dc_input="medium", mttfd_input="high",
             cat_output=3, outputs_used="3 of 3", en_mod_cut_by_safety_output=True, guard_locking=True,
             masking="series string: ISO/TR 24119 Medium at best", trip_ms=0, trip_ms_range=[0, 45],
             trip_path="door held locked until EN, MOD and the loop are off; if forced, as S-ILK-LG5925-2K"),
        (19, 24, 36), (0.4, 1, 2),
        "Cheapest bundle that meets all three asks of the safety study (PL d, guard locking, manual reset with EN and MOD dropped). The unlock request is not safety-rated (power to unlock: a failed controller keeps the door locked)."),
    "S-ILK-SC10-LOCK": (
        "Banner SC10-2roe for both chains (each device on its own input: no series masking) + D4SL-N guard lock + IDEM BPZ RFID coded switch on the same door + two contactors; unlock logic in the SC10",
        [("sc10", 1), ("d4sl", 1), ("bpz", 1), ("contactor", 2)] + CHAIN_STD,
        dict(pl="d", pl_e_possible=True, pl_input="e", pl_logic="e", pl_output="d", cat_input=4, dc_input="high", mttfd_input="high",
             cat_output=3, outputs_used="2 x 3 contacts", en_mod_cut_by_safety_output=True, guard_locking=True,
             masking="none (own inputs)", trip_ms=0, trip_ms_range=[0, 80],
             trip_path="door held locked by the SC10 until EN, MOD and the loop are off; if forced, BPZ 20-60 ms + SC10 (per its configuration summary)"),
        (20, 26, 40), (0.4, 1, 2),
        "Meets every ask with margin: PL e is reachable on the input and logic; the output stays at the conservative Cat 3 (PL d) until validated. SC10 configuration software is free (estimate: not read)."),
    "S-ILK-SC10-CODED": (
        "Banner SC10-2roe with two IDEM BPZ RFID coded switches (OSSD) on their own inputs, two contactors; no guard locking",
        [("sc10", 1), ("bpz", 2), ("contactor", 2)] + CHAIN_STD,
        dict(pl="d", pl_e_possible=True, pl_input="e", pl_logic="e", pl_output="d", cat_input=4, dc_input="high", mttfd_input="high",
             cat_output=3, outputs_used="2 x 3 contacts", en_mod_cut_by_safety_output=True, guard_locking=False,
             masking="none (OSSD, own inputs)", trip_ms=60, trip_ms_range=[30, 90],
             trip_path="BPZ response 20-60 ms (sheet) + SC10 (configuration summary; estimate 10-30 ms) -> MOD and EN low"),
        (18, 22, 34), (0.4, 1, 2),
        "Fastest to install and no tongue to align, but the slowest door trip (coded switches respond in up to 60 ms) and no guard locking."),
    "S-ILK-G9SP": (
        "Omron G9SP-N10S safety controller (10 inputs, 4 solid-state outputs) with the D4SL-N lock, a BPZ coded switch and two contactors",
        [("g9sp", 1), ("g9sp_sw", 1), ("d4sl", 1), ("bpz", 1), ("contactor", 2)] + CHAIN_STD,
        dict(pl="d", pl_e_possible=True, pl_input="e", pl_logic="e", pl_output="d", cat_input=4, dc_input="high", mttfd_input="high",
             cat_output=3, outputs_used="4 solid-state", en_mod_cut_by_safety_output=True, guard_locking=True,
             masking="none (own inputs)", trip_ms=0, trip_ms_range=[0, 80],
             trip_path="as S-ILK-SC10-LOCK"),
        (22, 28, 44), (0.4, 1, 3),
        "Same function as the SC10 bundle for about $400 more and a configurator to buy (estimate). Stock not shown."),
    "S-ILK-440C": (
        "Allen-Bradley 440C-CR30 (22 safety I/O) with the D4SL-N lock, a BPZ coded switch and two contactors",
        [("ab440c", 1), ("d4sl", 1), ("bpz", 1), ("contactor", 2)] + CHAIN_STD,
        dict(pl="d", pl_e_possible=True, pl_input="e", pl_logic="e", pl_output="d", cat_input=4, dc_input="high", mttfd_input="high",
             cat_output=3, outputs_used="4 solid-state", en_mod_cut_by_safety_output=True, guard_locking=True,
             masking="none (own inputs)", trip_ms=0, trip_ms_range=[0, 80], trip_path="as S-ILK-SC10-LOCK"),
        (22, 28, 44), (1, 3, 8),
        "More I/O than CuDED-1 needs; authorized-distributor price, lead 'contact sales'. Software (Connected Components Workbench) is free (estimate: not read)."),
    "S-ILK-PNOZM2": (
        "Pilz PNOZmulti 2 (PNOZ m B0) with the D4SL-N lock, a BPZ coded switch and two contactors",
        [("pnozm", 1), ("pnoz_sw", 1), ("d4sl", 1), ("bpz", 1), ("contactor", 2)] + CHAIN_STD,
        dict(pl="d", pl_e_possible=True, pl_input="e", pl_logic="e", pl_output="d", cat_input=4, dc_input="high", mttfd_input="high",
             cat_output=3, outputs_used="4 semiconductor", en_mod_cut_by_safety_output=True, guard_locking=True,
             masking="none (own inputs)", trip_ms=0, trip_ms_range=[0, 80], trip_path="as S-ILK-SC10-LOCK"),
        (22, 28, 44), (1, 1, 2),
        "Imported from the Netherlands (Tameson); configurator license price not read (estimate)."),
    "S-ILK-SAFEPLC": (
        "Safety PLC: Siemens S7-1200 F (CPU 1214FC + F-DI + F-DQ) running both chains, with the D4SL-N lock, a BPZ coded switch and two contactors",
        [("s7f", 1), ("d4sl", 1), ("bpz", 1), ("contactor", 2)] + CHAIN_STD,
        dict(pl="d", pl_e_possible=True, pl_input="e", pl_logic="e", pl_output="d", cat_input=4, dc_input="high", mttfd_input="high",
             cat_output=3, outputs_used="F-DQ", en_mod_cut_by_safety_output=True, guard_locking=True,
             masking="none (own inputs)", trip_ms=0, trip_ms_range=[0, 100], trip_path="as S-ILK-SC10-LOCK (plus the F-CPU cycle)"),
        (40, 60, 100), (2, 4, 10),
        "Most flexible and most work: a validated safety program, a paid safety license, and a programmer who knows TIA Portal (estimates)."),
}

BR = {
    "S-BR-PDA": (
        "Return-light monitor: Thorlabs PDA20CS2 InGaAs detector behind a 1080 nm bandpass at a pick-off on the head, comparator and latch made at BYU; fast path to MOD and EN, latched trip into the safety chain",
        BR_PDA, dict(trip_ms_fast=0.05, trip_ms_fast_range=[0.02, 0.1], trip_ms_latched=40, detector_bw_mhz=11,
                     path="detector (11 MHz) -> comparator -> MOD and EN low (Raycus modulation to 50 kHz) -> latch opens the safety input"),
        (6, 8, 14), (0.3, 0.5, 1),
        "Within LZ-08's $500-1,500. The laser has no back-reflection alarm (Raycus guide's alarm table), so this is the only return protection."),
    "S-BR-FGA": (
        "Return-light monitor made at BYU: Thorlabs FGA21 InGaAs photodiode, transimpedance amplifier, 1080 nm bandpass, comparator and latch",
        BR_FGA, dict(trip_ms_fast=0.05, trip_ms_fast_range=[0.02, 0.2], trip_ms_latched=40, detector_rise_ns=25,
                     path="photodiode (25 ns) -> BYU amplifier -> comparator -> MOD and EN low -> latch"),
        (10, 16, 28), (0.3, 0.5, 1),
        "About $300 cheaper; the amplifier must be designed, built and calibrated (estimate)."),
    "S-BR-NONE": (
        "No return monitor (rely on the laser): shown so the reason is on record",
        [], dict(trip_ms_fast=None, path="none: the Raycus RFL-C1000 guide lists no back-reflection alarm"),
        (0, 0, 0), (0, 0, 0),
        "Fails the safety study's ask (a return photodiode that trips the laser)."),
}

CTRL = {
    "K-LCNC-7I96S": (
        "LinuxCNC on an N100 mini PC with Mesa 7I96S + 7I84U, PWM-to-0-10 V converters, 24 V supply, cabinet and wiring (CuDED-1 as designed: BOM C01-C07)",
        LCNC_ASDESIGNED,
        dict(io_in=43, io_out=22, analog_out_native=1, axes=5, laser_power="isolated 0-10 V", permissives="HAL, realtime (not safety-rated)",
             fits_io_list=True, coordinated_motion=True, in_stock=False, maturity="high"),
        (55, 70, 120), (2, 4, 8),
        "Both Mesa cards read 'Out Of Stock' at 04:15 UTC; lead an estimate."),
    "K-LCNC-7I76EU": (
        "LinuxCNC on an N100 mini PC with one Mesa 7I76EU (5 step/dir, 32 in, 16 out, isolated 0-10 V, RS-485), PWM-to-0-10 V converters, 24 V supply, cabinet and wiring",
        LCNC_7I76EU,
        dict(io_in=32, io_out=16, analog_out_native=1, axes=5, laser_power="isolated 0-10 V", permissives="HAL, realtime (not safety-rated)",
             fits_io_list=True, coordinated_motion=True, in_stock=True, maturity="high"),
        (52, 66, 115), (0.4, 1, 2),
        "One card in stock (51) replaces two out-of-stock cards; 32 inputs cover the 28-31 of the I/O list with little spare (feeders 3-5 need the RS-485 port or a 7I84U later)."),
    "K-LCNC-7I76EU-MODBUS": (
        "As K-LCNC-7I76EU, with feeder and MFC set points from a Modbus 0-10 V module on the RS-485 port instead of PWM converters",
        [("7i76eu", 1), ("mesa_ship", 1), ("pc", 1), ("modbus_ao", 2)] + CAB,
        dict(io_in=32, io_out=16, analog_out_native=1, analog_out_modbus=8, axes=5, laser_power="isolated 0-10 V",
             permissives="HAL, realtime (not safety-rated)", fits_io_list=True, coordinated_motion=True, in_stock=True, maturity="medium"),
        (56, 72, 125), (0.4, 1, 2),
        "Cleaner analog set points (no PWM ripple) for about $80 more; Modbus polling (tens of ms) is fine for gas and feeders, not for the laser."),
    "K-DUET-6XD": (
        "Duet 3 6XD (external drivers) + 3HC expansion, RepRapFirmware laser mode, PWM-to-0-10 V for laser, feeders and MFCs, input conditioning, mini PC for the UI, same cabinet",
        [("duet6xd", 1), ("duet3hc", 1), ("pwm010", 6), ("lvlshift", 1), ("pc", 1)] + CAB,
        dict(io_in=20, io_out=14, analog_out_native=0, axes=6, laser_power="PWM through a converter (filtered: tens of ms)",
             permissives="macros and triggers (not realtime HAL)", fits_io_list=True, coordinated_motion=True, in_stock=True, maturity="medium"),
        (60, 80, 140), (0.4, 1, 2),
        "The design's named fallback. The laser's power command passes through a filtered PWM converter, which slows the start-up power ramp; I/O counts are estimates."),
    "K-KLIPPER": (
        "Klipper on a BIGTREETECH Octopus Pro with a Raspberry Pi 5 host, PWM-to-0-10 V converters, input conditioning, same cabinet",
        [("octopus", 1), ("pi5", 1), ("pwm010", 6), ("lvlshift", 1)] + CAB,
        dict(io_in=12, io_out=10, analog_out_native=0, axes=8, laser_power="PWM output pin through a converter",
             permissives="macros (3D-printer firmware)", fits_io_list=False, coordinated_motion=True, in_stock=True, maturity="low"),
        (70, 95, 160), (1, 2, 4),
        "Cheapest board, but too few inputs for the 28-31 the I/O list needs, no isolated I/O, and a printer firmware's macros for the permissives (estimates)."),
    "K-GRBLHAL": (
        "grblHAL on a Sienci SuperLongBoard, laser mode on its PWM output through a converter, input conditioning, same cabinet",
        [("slb", 1), ("pwm010", 6), ("lvlshift", 1), ("pc", 1)] + CAB,
        dict(io_in=8, io_out=6, analog_out_native=0, axes=4, laser_power="PWM through a converter",
             permissives="few auxiliary inputs; plugins", fits_io_list=False, coordinated_motion=True, in_stock=True, maturity="low"),
        (70, 95, 160), (1, 1.5, 3),
        "A router controller: the I/O list does not fit without extra boards (estimates)."),
    "K-LCNC-CLICK": (
        "LinuxCNC + Mesa 7I76EU for motion and the laser, with an AutomationDirect CLICK PLUS PLC as the gas and analog I/O node over Modbus TCP",
        LCNC_7I76EU + [("click_set", 1)],
        dict(io_in=48, io_out=32, analog_out_native=5, axes=5, laser_power="isolated 0-10 V (Mesa)",
             permissives="HAL + PLC ladder (neither safety-rated)", fits_io_list=True, coordinated_motion=True, in_stock=True, maturity="high"),
        (66, 84, 140), (0.4, 1, 2),
        "Analog set points and gas sequencing in a PLC; about $1,250 and about 14 h more than the Mesa alone (PR 294's CTL-IO-CLICK)."),
    "K-LCNC-S71200": (
        "LinuxCNC + Mesa 7I76EU for motion, with a Siemens S7-1200 (1214C) as the gas and analog I/O node",
        LCNC_7I76EU + [("s71200", 1), ("s7_aq", 1), ("tia", 1)],
        dict(io_in=46, io_out=26, analog_out_native=3, axes=5, laser_power="isolated 0-10 V (Mesa)",
             permissives="HAL + PLC (neither safety-rated)", fits_io_list=True, coordinated_motion=True, in_stock=False, maturity="high"),
        (70, 90, 150), (2, 4, 10),
        "The S7-1200 alone has no path interpolation for XY walls, so it sits beside the CNC; dearest PLC route and out of stock at the one seller read."),
    "K-BECKHOFF": (
        "Beckhoff CX embedded PC with EtherCAT I/O and stepper terminals, TwinCAT 3 NC I for interpolated motion",
        [("beckhoff", 1)] + CAB,
        dict(io_in=32, io_out=16, analog_out_native=4, axes=3, laser_power="EtherCAT analog terminal",
             permissives="PLC (IEC 61131), not safety-rated without TwinSAFE", fits_io_list=True, coordinated_motion=True, in_stock=None, maturity="high"),
        (80, 110, 180), (2, 4, 8),
        "Industrial and capable, but quote only, license costs, and a TwinCAT programmer (estimates)."),
}


def kit_parts(ilk_id, br_parts):
    return ILK[ilk_id][1] + br_parts + KIT_REST


ROWS = []


def add(option_id, area, label, parts, build_h, lead, wall_kw, compat, fm, safety_pass, notes, extra_src="", status_override=None):
    lo, ex, hi = cost(parts) if parts else (0.0, 0.0, 0.0)
    src = sources(parts) if parts else "custom-ded/pareto/subsystems/controls/README.md"
    if extra_src:
        src = extra_src + ("; " + src if src else "")
    ROWS.append(dict(option_id=option_id, area=area, label=label, cost_low=lo, cost_expected=ex, cost_high=hi,
                     lead_weeks_low=lead[0], lead_weeks_expected=lead[1], lead_weeks_high=lead[2],
                     build_hours=build_h, wall_kw=wall_kw, compat=compat, function_metrics=json.dumps(fm),
                     safety_pass=safety_pass, status=status_override or (status(parts) if parts else "model"),
                     source_url=src, read_utc=read_utc(parts) if parts else T, notes=notes))


RAYCUS = ("https://RuStan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf (Raycus CW fiber laser user guide, "
          "RFL-C100 to C1000: one interlock loop, DB9 SERVICE pins 6-7, passive, 5 V 20 mA, not latched; MOD 24 V; "
          "modulation 50-50,000 Hz; no back-reflection alarm; C1000 max power consumption 4,000 W; read 04:20 UTC)")

# fast track's own rows, re-read
fm_x = {}
lo, ex, hi = cost(LCNC_ASDESIGNED)
add("X-CONTROLS", "derived", "PC, I/O and wiring between motion, source, feeder and interlocks (re-read as CuDED-1's BOM C01-C07)",
    LCNC_ASDESIGNED, 70, (2, 4, 8), 0.3, "when=all", fm_x, "yes",
    "Fast track had $500/$1,200/$2,500, 1/1/2 weeks, 30 h (all estimate). Re-read: the BOM's C01-C07 at today's and the audit's prices; "
    "both Mesa cards out of stock (lead an estimate); hours scaled from PR 294's 106 h for 78 I/O points (estimate). "
    "Replace with K-LCNC-7I76EU (same function, in stock).")
s_laser_parts = kit_parts("S-ILK-ASDESIGNED", BR_PDA)
add("S-LASER", "safety",
    "Laser Class 1 kit: interlock chain, key, lit sign, OD 7+ eyewear, camera window, back-reflection photodiode, beam dump, thermal switches, O2 monitor; LSO SOP (re-read with the chain as designed)",
    s_laser_parts, 32, (0.4, 1, 2), 0.0, "safety=laser", {"covers": ["laser"], "pl": "c", "guard_locking": False,
                                                         "trip_ms_door": 25, "trip_ms_backreflection": 0.05},
    "no (PL c credited; no guard locking)",
    "Fast track had $6,678/$10,946/$15,214, 1/2/4 weeks, 30 h (estimate + listing). Re-read part by part: chain as BOM S01-S04 "
    "(+ one contactor), photodiode as S-BR-PDA, the rest from today's Thorlabs reads, the audit and PR 294. Cheaper than assumed, "
    "but the chain as designed credits only PL c and has no guard locking, which the safety study asks for: use S-LASER-K.",
    extra_src=RAYCUS)
add("S-LASER-K", "safety",
    "Laser Class 1 kit with the picked chain: SC10-2roe, D4SL-N guard lock + BPZ coded switch, two contactors, EN and MOD on a safety output; PDA20CS2 return monitor; the rest of S-LASER",
    kit_parts("S-ILK-SC10-LOCK", BR_PDA), 36, (0.4, 1, 2), 0.0, "safety=laser",
    {"covers": ["laser"], "pl": "d", "pl_e_possible": True, "guard_locking": True, "trip_ms_door": 0, "trip_ms_backreflection": 0.05},
    "yes", "Replaces S-LASER. Chain as S-ILK-SC10-LOCK; return monitor as S-BR-PDA.", extra_src=RAYCUS)
add("S-LASER-K2", "safety",
    "Laser Class 1 kit, runner-up chain: Dold LG5925 + G9SE-201, D4SL-N guard lock + INCH switch, two contactors; PDA20CS2 return monitor; the rest of S-LASER",
    kit_parts("S-ILK-LG5925-LOCK", BR_PDA), 34, (0.4, 1, 2), 0.0, "safety=laser",
    {"covers": ["laser"], "pl": "d", "guard_locking": True, "trip_ms_door": 0, "trip_ms_backreflection": 0.05},
    "yes", "Runner-up kit: about $250 cheaper than S-LASER-K, PL d with a series string (no margin to PL e).", extra_src=RAYCUS)

for oid, (label, parts, fm, h, lead, notes) in CTRL.items():
    add(oid, "controls", label, parts, h[1], lead, 0.3, "replaces=X-CONTROLS", dict(fm, build_hours_range=list(h)),
        "yes (no safety function)" if fm.get("fits_io_list") else "yes (no safety function); fails the I/O fit",
        notes + f" Build hours {h[0]}-{h[2]} (estimate).")

for oid, (label, parts, fm, h, lead, notes) in ILK.items():
    passes = fm["pl"] in "de" and fm["guard_locking"] and fm["en_mod_cut_by_safety_output"]
    sp = "yes" if passes else "no (" + ", ".join(
        x for x, bad in (("PL below d", fm["pl"] not in "de"), ("no guard locking", not fm["guard_locking"]),
                         ("EN and MOD not on a safety output", not fm["en_mod_cut_by_safety_output"])) if bad) + ")"
    add(oid, "safety", label, parts, h[1], lead, 0.0, "part_of=S-LASER;role=chain", dict(fm, build_hours_range=list(h)), sp,
        notes + f" Build hours {h[0]}-{h[2]} (estimate). PL by the IFA simplified method (pl.py; estimate).",
        extra_src=RAYCUS + "; custom-ded/pareto/subsystems/controls/pl.py")

for oid, (label, parts, fm, h, lead, notes) in BR.items():
    sp = "yes" if parts else "no (no return protection)"
    add(oid, "safety", label, parts, h[1], lead, 0.0, "part_of=S-LASER;role=backreflection", dict(fm, build_hours_range=list(h)), sp,
        notes + (f" Build hours {h[0]}-{h[2]} (estimate)." if parts else ""), extra_src=RAYCUS)

COLS = ["option_id", "area", "label", "cost_low", "cost_expected", "cost_high", "lead_weeks_low", "lead_weeks_expected",
        "lead_weeks_high", "build_hours", "wall_kw", "compat", "function_metrics", "safety_pass", "status", "source_url",
        "read_utc", "notes"]

if __name__ == "__main__":
    with open(os.path.join(HERE, "options.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in ROWS:
            w.writerow(r)
    for r in ROWS:
        print(f"{r['option_id']:24s} {r['cost_low']:>10.2f} {r['cost_expected']:>10.2f} {r['cost_high']:>10.2f}  "
              f"{r['lead_weeks_expected']:>4}  {r['build_hours']:>4}  {r['safety_pass']}")
