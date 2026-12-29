"""C-36: what the supervisor would read from a three-range Alpha Omega Series 3000 left on Auto.

    python analyzer_autorange.py <out.json>

The maker's manual (Rev 4.0619, section 5.2.6): a three-range analyzer's 4-20 mA output is full scale on whichever
range is in use ("12 mADC ... when the oxygen value is 25 ppm, 250 ppm or 2500 ppm" on a 0-50/500/5000 unit), and
"Without use of the TTL signals, the interface device cannot distinguish which range is in use". Section 5.2.6.1:
"The default setting from the factory is [Auto]".

The supervisor (PR 510 control/ftctl/hw/pinode.py MA_CHANNELS "o2_ppm": (0, 0.0, 10_000.0) and ma_to_value(); the
same scale in config.py analyzer_range_ppm, io-list.csv G-05 and PR 506's core map) reads the current on one fixed
0-10,000 ppm scale. The conversion below is that one line, written out again here so this check runs on its own.

Where the analyzer changes range is not in the manual's text, so two cases are run: it steps down when the oxygen
falls under 90 % or under 100 % of the next range's full scale. The conclusion is the same in both.
"""
import json
import sys

RANGES = (100.0, 1000.0, 10000.0)           # range code Y, the set PR 517 expects
START, ABORT = 1000.0, 1500.0               # control/ftctl/config.py on every head: layer start below, abort above


def supervisor_ppm(true_ppm, rng):
    ma = 4.0 + 16.0 * min(true_ppm / rng, 1.03)     # the analyzer's output on the range in use
    return 0.0 + (10000.0 - 0.0) * (min(ma, 20.5) - 4.0) / 16.0   # ma_to_value(volts, 0, 10000) with a 250 ohm shunt


def range_in_use(true_ppm, down_at):
    for r in RANGES:                                 # falling oxygen: the lowest range that holds the value
        if true_ppm <= down_at * r:
            return r
    return RANGES[-1]


out = {"ranges_ppm": RANGES, "start_below_ppm": START, "abort_above_ppm": ABORT, "cases": {}}
for down_at in (0.9, 1.0):
    rows = []
    for true in (9000, 5000, 2000, 1500, 1100, 950, 800, 500, 300, 150, 120, 95, 80, 50, 20, 12, 9, 5, 2):
        r = range_in_use(float(true), down_at)
        s = supervisor_ppm(float(true), r)
        rows.append(dict(true_ppm=true, range_in_use_ppm=r, mA=round(4 + 16 * true / r, 2), supervisor_reads_ppm=round(s),
                         times_high=round(s / true, 1), layer_may_start=s < START, abort=s > ABORT))
    # the bands of true oxygen in which the supervisor would let a layer start
    ok, band, lo = [], None, None
    grid = [10 ** (4 - i / 2000) for i in range(0, 8001)]      # 10,000 ppm down to 1 ppm
    for t in grid:
        good = supervisor_ppm(t, range_in_use(t, down_at)) < START
        if good and band is None:
            band = t
        if not good and band is not None:
            ok.append((round(lo, 1), round(band, 1)))
            band = None
        lo = t
    if band is not None:
        ok.append((round(grid[-1], 1), round(band, 1)))
    out["cases"][f"steps down at {int(down_at * 100)} % of the lower range"] = dict(
        rows=rows, true_ppm_bands_where_a_layer_may_start=ok)
json.dump(out, open(sys.argv[1], "w"), indent=1)
for k, v in out["cases"].items():
    print(k)
    for r in v["rows"]:
        print("  true %5d ppm  range %6d  %5.2f mA  supervisor %6d ppm  x%-5s start=%s abort=%s" % (
            r["true_ppm"], r["range_in_use_ppm"], r["mA"], r["supervisor_reads_ppm"], r["times_high"],
            r["layer_may_start"], r["abort"]))
    print("  a layer may start only at true ppm in:", v["true_ppm_bands_where_a_layer_may_start"])
