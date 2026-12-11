"""Two checks for the 120 V laser study (2026-12-11): what a 200-300 W laser does to FT-1's AlSi10Mg window and build
times, and how much current each 120 V candidate draws against CB 154's circuits.

1. Process. Uses process/meltpool.py unchanged: Eagar-Tsai with A = 0.20 fitted to 15 published AlSi10Mg tracks, the
   76 um spot (5 mm collimated beam, LINOS f = 254 mm), a 200 C plate and 30 um layers. For each laser cap it searches
   power (up to the cap, 5 W steps), speed (0.30-1.25 m/s, 0.05 m/s steps; 1.25 m/s is the hurrySCAN 25's marking
   speed) and hatch (the widest, in 0.01 mm steps up to 0.12 mm, that keeps Tang's lack-of-fusion sum <= 0.45), with
   King's normalized enthalpy <= 22.5 (0.75 of the keyhole threshold, 30). These are the margins of the round-2 set,
   255 W at 1.25 m/s and 0.10 mm. It keeps the set with the fastest area rate, v x hatch, then scales the laser-on time
   a layer by that rate against the 255 W set's, using process/README.md's figures for the first build (Ø40) and the
   T3 bars. Jumps, delays and the recoat stay as they are.

2. Budget. Current at 120 V for each candidate at full output, from its data sheet's input figure (AC input power,
   a current range, or 48 V DC power through a 48 V supply at 92 % efficiency), with a power factor of 0.95. It checks
   each against the continuous limit (80 % of the breaker) of a 20, 30 or 35 A circuit, alone or shared with FT-1's
   other 120 V loads (circuit B in control/power-budget.csv: 15.2 A, the sum of rated inputs).

Run: python desktop-lpbf/fast-track/sourcing/power_120v_check.py
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "process"))
import meltpool as mp  # noqa: E402

A, T0, H_UM, T_UM = 0.20, 200.0, 100.0, 30.0
TANG_MAX, KING_MAX, V_CAP = 0.45, 0.75 * mp.KING_TH, 1.25
W0 = mp.W0[5.0]

# process/README.md: per layer, the list time and the energy delivered at the 255 W starting set
BUILDS = {
    "Ø40 first build (10 mm, 333 layers)": dict(list_s=3.40, recoat_s=3.07, E_J=746.0, layers=333),
    "T3 bars (11 mm, 367 layers)": dict(list_s=34.3, recoat_s=5.6, E_J=8321.0, layers=367),
}


def best_set(P_cap):
    best = None
    for P in [float(x) for x in range(100, int(P_cap) + 1, 5)]:
        v = 0.30
        while v <= V_CAP + 1e-9:
            king = float(mp.king_enthalpy(mp.ALSI10MG, P, v, A, W0))
            if king <= KING_MAX:
                t = mp.track(mp.ALSI10MG, P, v, A, T0, W0)
                d = t["D_um"]
                if d > T_UM / math.sqrt(TANG_MAX):
                    h = math.floor(t["W_um"] * math.sqrt(TANG_MAX - (T_UM / d) ** 2) / 10 + 1e-9) / 100.0
                    h = min(h, 0.12)
                    if h >= 0.05:
                        rate = v * h
                        if best is None or rate > best["rate"] + 1e-12:
                            best = dict(P=P, v=round(v, 2), h=h, W=t["W_um"], D=d, king=king, rate=rate,
                                        tang=mp.tang_value(t["W_um"], d, h * 1e3, T_UM),
                                        Ev=P / (v * 1e3 * h * (T_UM / 1e3)))
            v += 0.05
    return best


def process():
    print(f"AlSi10Mg, A {A}, plate {T0:.0f} C, layer {T_UM:.0f} um, spot 2w0 {2 * W0 * 1e6:.0f} um; "
          f"Tang <= {TANG_MAX}, King <= {KING_MAX}, v <= {V_CAP} m/s, hatch <= 0.12 mm\n")
    ref = mp.track(mp.ALSI10MG, 255.0, 1.25, A, T0, W0)
    rate255 = 1.25 * 0.10
    print(f"Reference, the round-2 set: 255 W, 1.25 m/s, 0.10 mm: W {ref['W_um']:.0f} D {ref['D_um']:.0f} um, "
          f"Tang {mp.tang_value(ref['W_um'], ref['D_um'], 100.0, T_UM):.2f}, "
          f"King {float(mp.king_enthalpy(mp.ALSI10MG, 255.0, 1.25, A, W0)):.1f}\n")
    print("| Laser cap | Power used | Speed | Hatch | Pool W x D (um) | Tang | King | J/mm3 | Area rate vs the 255 W set |")
    print("|---|---|---|---|---|---|---|---|---|")
    sets = {}
    for cap in (150.0, 200.0, 250.0, 300.0, 400.0):
        b = best_set(cap)
        sets[cap] = b
        print(f"| {cap:.0f} W | {b['P']:.0f} W | {b['v']:.2f} m/s | {b['h']:.2f} mm | {b['W']:.0f} x {b['D']:.0f} | "
              f"{b['tang']:.2f} | {b['king']:.1f} | {b['Ev']:.0f} | {b['rate'] / rate255:.2f} |")
    print("\nList time a layer scaled by the area rate, and the build with no dwell:\n")
    print("| Build | Laser cap | List a layer | Layer, no dwell | Build, no dwell |")
    print("|---|---|---|---|---|")
    for name, b in BUILDS.items():
        on255 = b["E_J"] / 255.0
        overhead = b["list_s"] - on255           # jumps and delays, unchanged
        for cap in (200.0, 250.0, 300.0, 400.0):
            lst = on255 * rate255 / sets[cap]["rate"] + overhead
            per = lst + b["recoat_s"]
            print(f"| {name} | {cap:.0f} W | {lst:.1f} s | {per:.1f} s | {per * b['layers'] / 3600:.2f} h |")


# 2. The 120 V budget
V_LINE, PF, ETA_48V = 120.0, 0.95, 0.92
B_RATED_A = 15.2                 # control/power-budget.csv, circuit B: sum of rated inputs (558 W typical, 1307 W max)
CIRCUITS_A = (20, 30, 35)
# (id, laser, kind, value, basis). kind "W": AC input power; "VA@100": volts x amps at 100 V, the top of the data sheet's
# current range; "DC": the 48 V module's input power, fed from a 48 V supply on 120 V.
CANDIDATES = [
    ("L1v1", "IPG YLR-300-AC, new", "W", 1000.0, "GoPhotonics 1000 W; IPG sheet 2/26: 100-240 V"),
    ("L1v2", "IPG YLR-300-AC, used", "W", 1000.0, "as L1v1"),
    ("L1v3", "IPG YLR-200-AC, used", "W", 700.0, "GoPhotonics 700 W"),
    ("L1b", "IPG YLR-200-SM-EOS, the listed backup", "W", 800.0, "older IPG YLR-SM sheet: 110-230 V, 800 W typical"),
    ("L1v4", "SPI redPOWER QUBE AC 300", "VA@100", 12.0, "SPI sheet: 5-12 A over 100-240 V"),
    ("L1v5", "SPI redPOWER QUBE AC 500", "VA@100", 20.0, "SPI sheet: 8-20 A over 100-240 V"),
    ("L1v7", "IPG YLM-200-AC + 48 V supply", "DC", 600.0, "IPG YLM-SM sheet: 48 V DC, 600 W"),
    ("L1v6", "IPG YLM-300-AC + 48 V supply", "DC", 900.0, "IPG YLM-SM sheet: 900 W"),
    ("L1v6", "IPG YLM-400-AC + 48 V supply", "DC", 1200.0, "IPG YLM-SM sheet: 1200 W"),
    ("L1v8", "JPT CW-200 SM + 48 V supply", "DC", 750.0, "JPT sheet (Astron Japan): 48 V DC, 750 W max"),
    ("L1v8", "JPT CW-300 SM + 48 V supply", "DC", 1200.0, "JPT sheet: 1200 W max"),
    ("L1v8", "JPT CW-500 SM + 48 V supply", "DC", 2000.0, "JPT sheet: 2000 W max"),
    ("L1v9", "Raycus RFL-C330-LM + 48 V supply", "DC", 48.0 * 30.0, "Laser Resale 7955: 48 V DC, 30 A max"),
]


def amps_120(kind, value):
    if kind == "W":
        return value / (V_LINE * PF)
    if kind == "VA@100":
        return value * 100.0 / V_LINE
    return value / ETA_48V / (V_LINE * PF)


def budget():
    print(f"\n120 V budget: power factor {PF}, 48 V supply efficiency {ETA_48V:.0%}; continuous limit 80 % of the breaker; "
          f"FT-1's other 120 V loads (circuit B) {B_RATED_A} A rated\n")
    head = ["Laser (parts.csv id)", "Current at 120 V"] + [f"own {c} A" for c in CIRCUITS_A[:2]] + \
           [f"{c} A shared with B" for c in CIRCUITS_A]
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for pid, name, kind, value, _basis in CANDIDATES:
        a = amps_120(kind, value)
        own = ["fits" if a <= 0.8 * c else "no" for c in CIRCUITS_A[:2]]
        shared = ["fits" if a + B_RATED_A <= 0.8 * c + 1e-9 else "no" for c in CIRCUITS_A]
        print(f"| {name} ({pid}) | {a:.1f} A | " + " | ".join(own + shared) + " |")
    print("\nRoom left for a laser, and the output power that buys at 25-33 % wall-plug efficiency:\n")
    print("| Circuit | Continuous limit | Left for the laser alone | Output | Left when shared with B | Output |")
    print("|---|---|---|---|---|---|")
    for c in CIRCUITS_A:
        lim = 0.8 * c
        alone_w, shared_w = lim * V_LINE * PF, max(0.0, lim - B_RATED_A) * V_LINE * PF
        print(f"| {c} A | {lim:.0f} A | {lim:.0f} A ({alone_w:.0f} W) | {0.25 * alone_w:.0f}-{0.33 * alone_w:.0f} W | "
              f"{max(0.0, lim - B_RATED_A):.1f} A ({shared_w:.0f} W) | {0.25 * shared_w:.0f}-{0.33 * shared_w:.0f} W |")


def main():
    process()
    budget()


if __name__ == "__main__":
    main()
