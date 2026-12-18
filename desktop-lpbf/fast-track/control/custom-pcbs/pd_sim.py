"""ngspice check of the photodiode front end's transimpedance stage (issue 552): bandwidth, peaking, step response
and noise at each of its four gains, for the return channel's InGaAs diode and the Si option.

    python pd_sim.py        # needs ngspice on the PATH (apt install ngspice)

The amplifier is TI's own OPA380 PSpice model (SBOC035 rev. B, "all-in-one": open-loop gain and phase, input
capacitance, voltage and current noise, the output stage's swing). It is TI's copyright, so it is not committed here:
the script downloads it from ti.com into a cache outside the repository and checks its sha256 first. ngspice reads it
in PSpice-compatible mode (ngbehavior=psa).

The circuit is the concept in README.md's "For later: the photodiode front end":
- single 5 V supply; the non-inverting input and the photodiode's anode both sit on a 0.5 V reference, so the diode
  works at zero bias (photovoltaic mode) and the output idles at 0.5 V. The first draft had 0.1 V, just above the
  OPA380's 60-100 mV swing limit; this script also runs each gain from dark at 0.1 V, which shows the loop slowing and
  peaking there (the output stage is near its limit), so the reference moved up;
- the photodiode: its capacitance and shunt resistance from the maker's datasheet, with the photocurrent pulled out
  of the inverting input, so the output rises from 0.5 V towards 4.4 V (the OPA380's swing limit at 5 V);
- the gain switch (TMUX6104) on the output side of the four feedback networks: the selected network's 200 ohm
  on-resistance (the maximum) in series, the other three each ending in the switch's 1.6 pF off-capacitance, and its
  3.8 pF drain capacitance on the output;
- each feedback capacitor starts at the OPA380 datasheet's equation 1 (later_parts.py), never less than the
  resistor's own 0.2 pF, and is raised 10 % at a time until the response peaks by no more than 0.5 dB;
- the bandwidth, peaking and noise are small-signal figures at mid-scale (2.25 V out), as TI's own curves are taken at
  V_OUT = V_S/2; the step response starts from dark (0.5 V) and rises to 80 % of full scale.

Writes out/pd-tia-sim.csv and the pd-sim block in README.md. The noise figures are the model's, integrated in this
script; the responsivities are read off the makers' datasheets (see DIODES).
"""
from __future__ import annotations

import csv
import hashlib
import io
import math
import pathlib
import shutil
import subprocess
import tempfile
import time
import urllib.request
import zipfile

import later_parts as L
import phb_parts as P

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out" / "pd-tia-sim.csv"
CACHE = pathlib.Path(tempfile.gettempdir()) / "ft1-custom-pcbs-cache"
MODEL_URL = "https://www.ti.com/lit/zip/SBOC035"
MODEL_ZIP_SHA256 = "97faea67832e5395eba50ee1c0d0fcafb6230b4a0e7f06a10d1cae5c47b5d7a7"   # SBOC035 rev. B, read 2026-12-17
MODEL_LIB_SHA256 = "a7d69ddb569293e68eb43ad91510e5e2fde3799acbff6ab351d642fc6bd7677b"

VCC, VREF, VMAX = 5.0, 0.5, 4.4   # supply, reference, the top of the useful output (OPA380: 0.4-0.6 V below V+)
VREF_LOW = 0.1                     # the reference first drafted: checked from dark, to show why it moved to 0.5 V
R_ON, C_S_OFF, C_D_OFF = 200.0, 1.6e-12, 3.8e-12   # TMUX6104: on-resistance (max), off source / drain capacitance
R_LOAD = 100e3                     # the OPA2810 scaling stage's input and feedback network (estimate)
F_LO, F_HI = 10.0, 100e6           # analysis band, Hz
F_SCOPE = 20e6                     # the PicoScope 4824A's analog bandwidth: the noise is integrated up to here
PEAK_MAX = 0.5                     # dB: the flattest response worth having; C_F is raised until peaking is below this

# name, capacitance at 0 V, shunt resistance, the wavelength its optical figures are given at, responsivity there
# (A/W), and the source of each. The return channel sees the laser's own 1070 nm; the Si option would see the melt
# pool's light below the coaxial dichroic's 1000 nm edge, so its figures are at 850 nm, where its datasheet rates it.
DIODES = [
    ("MTPD1346D-100, InGaAs (return channel)", 60e-12, 2e6, "1070 nm", 0.42,
     "Marktech's datasheet (2024-12-03): 60 pF at 0 V, a shunt resistance of 2 MΩ (typical, at 10 mV), and 0.42 A/W "
     "at 1070 nm from its quantum-efficiency curve (about 49 %)"),
    ("BPW 34 S, Si (coaxial option)", 72e-12, 1e9, "850 nm", 0.62,
     "ams OSRAM's datasheet: 72 pF at 0 V and 0.62 A/W at 850 nm; a shunt resistance of 1 GΩ (estimate, from its 2 nA "
     "dark current at 10 V)"),
]


def model_lib() -> pathlib.Path:
    """TI's OPA380.LIB, downloaded once into the cache and checked."""
    CACHE.mkdir(exist_ok=True)
    lib = CACHE / "OPA380.LIB"
    if lib.exists() and hashlib.sha256(lib.read_bytes()).hexdigest() == MODEL_LIB_SHA256:
        return lib
    req = urllib.request.Request(MODEL_URL, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=60).read()
    if hashlib.sha256(data).hexdigest() != MODEL_ZIP_SHA256:
        raise SystemExit(f"{MODEL_URL}: sha256 differs from the one checked on 2026-12-17; read the new model first")
    body = zipfile.ZipFile(io.BytesIO(data)).read("OPA380.LIB")
    if hashlib.sha256(body).hexdigest() != MODEL_LIB_SHA256:
        raise SystemExit("OPA380.LIB inside the zip differs from the one checked on 2026-12-17")
    lib.write_bytes(body)
    return lib


def cf_for(rf: float, cd: float) -> float:
    """Equation 1 of the OPA380 datasheet: the feedback capacitance (stray included) for a Butterworth response."""
    ctot = cd + L.C_AMP
    return max(1 / (2 * math.pi * rf * math.sqrt(L.GBW / (4 * math.pi * rf * ctot))), L.C_STRAY)


def eq_f3db(rf: float, cd: float) -> float:
    ctot = cd + L.C_AMP
    f = math.sqrt(L.GBW / (2 * math.pi * rf * ctot))
    if cf_for(rf, cd) <= L.C_STRAY:
        f = min(f, 1 / (2 * math.pi * rf * L.C_STRAY))
    return f


def netlist(lib: pathlib.Path, rf: float, cf: float, cd: float, rsh: float, i_step: float, t_stop: float,
            vref: float = VREF, i_dc: float | None = None) -> str:
    i_dc = 0.5 * (VMAX - vref) / rf if i_dc is None else i_dc
    lines = [f"* OPA380 TIA, RF={rf:g}, CD={cd:g}", f".include {lib}",
             f"VCC vcc 0 {VCC}", f"VREF ref 0 {vref}",
             # photocurrent out of the inverting input into the anode's reference (zero bias)
             # DC at mid-scale for the small-signal analyses (TI's curves are taken at V_OUT = V_S/2; at the 0.1 V idle
             # the output stage sits near its swing limit and the loop is slower); the step starts from dark
             f"IPD inn ref DC {i_dc:g} AC 1 PULSE(0 {i_step:g} 1u 1n 1n {t_stop:g} {4 * t_stop:g})",
             f"CD inn ref {cd:g}", f"RSH inn ref {rsh:g}",
             "XU1 ref inn vcc 0 out OPA380",
             f"RF inn s1 {rf:g}", f"CF inn s1 {cf:g}", f"RON s1 out {R_ON:g}",
             f"CDOFF out 0 {C_D_OFF:g}", f"RL out 0 {R_LOAD:g}"]
    for k, rj in enumerate([g for g in L.GAINS if g != rf], start=2):   # the three networks switched off
        lines += [f"RF{k} inn s{k} {rj:g}", f"CF{k} inn s{k} {cf_for(rj, cd):g}", f"CS{k} s{k} 0 {C_S_OFF:g}"]
    lines += [".control", "set wr_singlescale", "set wr_vecnames",
              "op", "print v(out)",
              f"ac dec 100 {F_LO:g} {F_HI:g}",
              "wrdata ac.txt vdb(out)",
              f"noise v(out) IPD dec 100 {F_LO:g} {F_HI:g}",
              "setplot noise1", "wrdata noise.txt onoise_spectrum inoise_spectrum",
              f"tran {t_stop / 2000:g} {t_stop:g}",
              "wrdata tran.txt v(out)",
              ".endc", ".end"]
    return "\n".join(lines) + "\n"


def read_cols(path: pathlib.Path):
    rows = [ln.split() for ln in path.read_text().splitlines() if ln.strip()]
    return [list(map(float, r)) for r in rows[1:]]


def run(lib, rf, cd, rsh, cf, vref=VREF, i_dc=None):
    f_eq = eq_f3db(rf, cd)
    t_stop = max(20 / f_eq, 5e-6) + 1e-6
    i_step = 0.8 * (VMAX - vref) / rf
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / ".spiceinit").write_text("set ngbehavior=psa\n")
        (d / "tia.cir").write_text(netlist(lib, rf, cf, cd, rsh, i_step, t_stop, vref, i_dc))
        r = subprocess.run(["ngspice", "-b", "tia.cir"], cwd=d, capture_output=True, text=True, timeout=600)
        if r.returncode != 0 or not (d / "tran.txt").exists():
            raise SystemExit(f"ngspice failed for RF={rf:g}:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
        v_idle = next(float(ln.split("=")[1]) for ln in r.stdout.splitlines() if ln.strip().startswith("v(out) ="))
        ac = read_cols(d / "ac.txt")
        nz = read_cols(d / "noise.txt")
        tr = read_cols(d / "tran.txt")
    # bandwidth and peaking
    z0 = next(db for f, db in ac if f >= 100.0)
    peak = max(db for _, db in ac) - z0
    f3 = next(f for f, db in ac if f > 100.0 and db < z0 - 3.0)
    # noise: output rms over 10 Hz-20 MHz (trapezoid on the log grid), and the input-referred density at 10 kHz
    def integ(f_top):
        s, prev = 0.0, None
        for f, on, _ in nz:
            if f > f_top:
                break
            if prev:
                s += 0.5 * (prev[1] ** 2 + on ** 2) * (f - prev[0])
            prev = (f, on)
        return math.sqrt(s)
    v_rms = integ(F_SCOPE)
    v_rms_bw = integ(f3)
    i_10k = next(inn for f, _, inn in nz if f >= 1e4)
    # step: 10-90 % rise and overshoot, from the 1 us step start
    t0, v0 = 1e-6, vref
    v_end = sum(v for t, v in tr[-20:]) / 20
    dv = v_end - v0
    t10 = next(t for t, v in tr if t > t0 and v >= v0 + 0.1 * dv)
    t90 = next(t for t, v in tr if t > t0 and v >= v0 + 0.9 * dv)
    over = max(0.0, (max(v for _, v in tr) - v_end) / dv * 100)
    return dict(rf=rf, cf=cf, f3_eq=f_eq, f3_sim=f3, peak_db=peak, z0_db=z0, v_idle=v_idle,
                rise=t90 - t10, overshoot=over, v_rms=v_rms, v_rms_bw=v_rms_bw, i_10k=i_10k, i_step=i_step)


def fmt_f(f):
    return f"{f / 1e6:.2f} MHz" if f >= 1e6 else f"{f / 1e3:.0f} kHz"


def fmt_t(t):
    return f"{t * 1e9:.0f} ns" if t < 1e-6 else f"{t * 1e6:.2f} µs"


def main():
    if not shutil.which("ngspice"):
        raise SystemExit("ngspice is not on the PATH (apt install ngspice)")
    lib = model_lib()
    rows = []
    for name, cd, rsh, wl, resp, src in DIODES:
        for rf in L.GAINS:
            eq = run(lib, rf, cd, rsh, cf_for(rf, cd))      # equation 1's capacitor
            r, cf = eq, cf_for(rf, cd)
            for _ in range(30):                               # raise it 10 % at a time until the response is flat
                if r["peak_db"] <= PEAK_MAX:
                    break
                cf *= 1.1
                r = run(lib, rf, cd, rsh, cf)
            r.update(cf_eq=eq["cf"], f3_sim_eq=eq["f3_sim"], peak_db_eq=eq["peak_db"])
            low = run(lib, rf, cd, rsh, r["cf"], vref=VREF_LOW, i_dc=0.0)   # the first draft's 0.1 V, from dark
            r.update(f3_dark_low=low["f3_sim"], peak_dark_low=low["peak_db"])
            fs = (VMAX - VREF) / rf
            r.update(diode=name, cd=cd, rsh=rsh, wavelength=wl, resp=resp, source=src,
                     full_scale_w=fs / resp, nep_10k=r["i_10k"] / resp,
                     dyn_range=(VMAX - VREF) / r["v_rms"])
            rows.append(r)
            print(f"{name[:14]} RF={rf:>8g}: f3 eq {fmt_f(r['f3_eq'])}, sim {fmt_f(r['f3_sim'])}, "
                  f"peak {r['peak_db']:.2f} dB, rise {fmt_t(r['rise'])}, over {r['overshoot']:.1f} %, "
                  f"noise {r['v_rms'] * 1e3:.2f} mV rms, in {r['i_10k'] * 1e12:.3f} pA/rtHz, idle {r['v_idle']:.4f} V")
    OUT.parent.mkdir(exist_ok=True)
    keys = ["diode", "rf", "cf_eq", "f3_eq", "f3_sim_eq", "peak_db_eq", "cf", "f3_sim", "peak_db", "rise",
            "overshoot", "f3_dark_low", "peak_dark_low", "v_idle", "v_rms", "v_rms_bw",
            "i_10k", "nep_10k", "full_scale_w", "dyn_range", "cd", "rsh", "wavelength", "resp", "source"]
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{r[k]:.4g}" if isinstance(r[k], float) else r[k]) for k in keys})

    T = ["| Diode | Gain | C<sub>F</sub> | Bandwidth: equation 2, ngspice (peaking) | 10-90 % rise, overshoot | "
         "From dark with the first draft's 0.1 V reference | Output noise to 20 MHz | Input noise at 10 kHz (NEP) | "
         "Full scale |",
         "|---|---|---:|---|---|---|---:|---|---:|"]
    for r in rows:
        g = f"{r['rf'] / 1e3:.0f} kV/A" if r["rf"] < 1e6 else f"{r['rf'] / 1e6:.0f} MV/A"
        bw = fmt_f(r["f3_sim"])
        bw = f"**{bw}**" if r["f3_sim"] < L.TARGET else bw
        fs = r["full_scale_w"]
        fs = f"{fs * 1e3:.2f} mW" if fs >= 1e-3 else f"{fs * 1e6:.1f} µW"
        T.append(f"| {r['diode'].split(',')[0]} | {g} | {r['cf'] * 1e12:.2f} pF | {fmt_f(r['f3_eq'])}, {bw} "
                 f"({r['peak_db']:.1f} dB) | {fmt_t(r['rise'])}, {r['overshoot']:.0f} % | "
                 f"{fmt_f(r['f3_dark_low'])} ({r['peak_dark_low']:.1f} dB) | "
                 f"{r['v_rms'] * 1e3:.2f} mV rms | {r['i_10k'] * 1e12:.2f} pA/√Hz "
                 f"({r['nep_10k'] * 1e12:.2f} pW/√Hz at {r['wavelength']}) | {fs} at {r['wavelength']} |")
    T += ["", f"Simulated {time.strftime('%Y-%m-%d', time.gmtime())} in ngspice with TI's OPA380 model (SBOC035 rev. B). "
          "Bold is under bom-full's 100 kHz target."]
    T += ["", "Sources of the diode figures: " + "; ".join(f"{n.split(',')[0]}: {s}" for n, *_, s in DIODES) + "."]
    readme = HERE / "README.md"
    readme.write_text(P.replace_block(readme.read_text(), "pd-sim", "\n".join(T)))


if __name__ == "__main__":
    main()
