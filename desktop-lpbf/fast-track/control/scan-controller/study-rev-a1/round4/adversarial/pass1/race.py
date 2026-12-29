#!/usr/bin/env python3
"""Item 6 variant: RESET terminal held at field 24 V (stuck button), field 24 V dips and returns.
Order of events at the latch U56: D and /CLR = PERMITS_OK (from IN1, IN2), CLK = BTN = NOT BTN_RC (Schmitt).
Simulated with ngspice; parts' values from round4/design.py; opto and LED models are simple stand-ins."""
import subprocess, re, sys, json
NET = """* reset race
.param tdip={tdip} trise={trise}
V24 f24 0 PWL(0 24 5m 24 5.05m 0 {{5.05m+tdip}} 0 {{5.05m+tdip+trise}} 24)
* IN1 (and IN2, the same): R41 4.7k, D41 green, U41 LED; no capacitor
R41 f24 fa1 4.7k
D51 0 fa1 D4148
D41 fa1 fl1 LEDG
VS1 fl1 k1 0
DU41 k1 0 LEDIR
BP1 ph1 0 V = {ctr}*I(VS1)
RP1 ph1 phf1 1k
CP1 phf1 0 {{{tau}/1k}}
BC1 in1 0 I = max(V(phf1),0)*tanh(max(V(in1),0)/0.05)
R51 v33 in1 10k
CI1 in1 0 10p
* RESET input: R45 4.7k, C80 1u across the LEDs, D45 green, U45 LED; button stuck closed = FIN5 on the field 24 V
R45 f24 fa5 4.7k
C80 fa5 0 {c80}
D55 0 fa5 D4148
D45 fa5 fl5 LEDG
VS5 fl5 k5 0
DU45 k5 0 LEDIR
BP5 ph5 0 V = {ctr}*I(VS5)
RP5 ph5 phf5 1k
CP5 phf5 0 {{{tau}/1k}}
BC5 btnrc 0 I = max(V(phf5),0)*tanh(max(V(btnrc),0)/0.05)
R63 v33 btnrc 10k
C64 btnrc 0 100n
V33 v33 0 3.3
.model LEDG D(IS=1e-18 N=2.2 RS=5)
.model LEDIR D(IS=1e-14 N=1.7 RS=2)
.model D4148 D(IS=2.5n N=1.75 RS=0.6)
.tran 2u {tstop} 0 2u
.control
run
meas tran in1_off WHEN v(in1)=2.0 RISE=1 TD=5m
meas tran btn_release WHEN v(btnrc)={vtp} RISE=1 TD=5m
meas tran permits_back WHEN v(in1)={vin} FALL=1 TD={tret}
meas tran clk_edge WHEN v(btnrc)={vtn} FALL=1 TD={tret}
meas tran btnrc_peak MAX v(btnrc) FROM=5m TO={tstop}
.endc
.end
"""
rows = []
for tdip, trise, c80, vtn, ctr in [(20e-3, 50e-6, "1u", 1.0, 1.0), (20e-3, 50e-6, "1u", 1.5, 3.0), (20e-3, 50e-6, "1u", 0.7, 0.5),
                                   (20e-3, 10e-3, "1u", 1.0, 1.0), (3e-3, 50e-6, "1u", 1.0, 1.0), (1.5e-3, 50e-6, "1u", 1.0, 1.0),
                                   (0.5e-3, 50e-6, "1u", 1.0, 1.0), (20e-3, 50e-6, "1p", 1.0, 1.0)]:
    tret = 5.05e-3 + tdip
    net = NET.format(tdip=tdip, trise=trise, c80=c80, ctr=ctr, tau=10e-6, vtp=2.0, vtn=vtn, vin=1.5, tret=tret, tstop=tret + trise + 8e-3)
    open("race.cir", "w").write(net)
    out = subprocess.run(["ngspice", "-b", "race.cir"], capture_output=True, text=True, timeout=120).stdout
    m = {k: float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-+0-9.eE]+)", out, re.M)}
    pb, ce = m.get("permits_back"), m.get("clk_edge")
    rel = m.get("btn_release")
    verdict = ("no clock edge: BTN_RC never rose past VT+ in the dip (peak %.2f V)" % m.get("btnrc_peak", 0)) if rel is None or ce is None else (
        "LATCH SETS BY ITSELF: clock edge %.0f us after the permits are back" % ((ce - pb) * 1e6) if pb is not None and ce > pb else "clock edge first: latch stays clear")
    rows.append(dict(dip_ms=tdip * 1e3, rise_ms=trise * 1e3, C80=c80, VTminus=vtn, CTR=ctr,
                     permits_back_us=None if pb is None else round((pb - tret) * 1e6), clk_edge_us=None if ce is None else round((ce - tret) * 1e6), verdict=verdict))
for r in rows:
    print(r)
