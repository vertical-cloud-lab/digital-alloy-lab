"""Behavioral ngspice models shared by the gate/watchdog and laser-output simulations (issue 551).

Each model takes its numbers from the data sheet named in its comment (read 2026-12-17); where a data sheet gives no
figure, the value is marked as an estimate.
"""

# 74LVC1G123 retriggerable monostable (TI SN74LVC1G123 SCES586E; Nexperia 74LVC1G123): A tied low, B rising edge
# triggers (and retriggers). tw = K x Rext x Cext. TI's table: Rext 10 k, Cext 0.01 uF -> 100 us typ, 110 us max at
# 3.3 V (K 1.0-1.1); TI Fig. 5-6: K ~1.2 at Cext 1000 pF, ~1.1 at 0.01 uF, ~1.0 at 0.1 uF. Model: the trigger
# discharges Cext through a 0.5 ohm switch for `tdis`, then Cext charges through Rext; Q falls when it reaches
# VCC x (1 - exp(-K)). Q comes up low at power-up (TI: glitch-free power-up reset) and CLR low forces Q low. A rising
# CLR with B high (A low) also triggers a pulse (the data sheets' function table: CLR rising, A L, B H -> pulse).
MONO = """
.subckt mono b clr q vcc params: rext=30.1k cext=1n k=1.2 tdis=30n
Rbd b bd 1k
Cbd bd 0 {tdis/1k}
Rcd clr cd 1k
Ccd cd 0 {tdis/1k}
Btrig trig 0 V = ((V(b) > 1.65 && V(bd) < 1.55) || (V(clr) > 1.65 && V(cd) < 1.55 && V(b) > 1.65)) ? 3.3 : 0
Sdis cx 0 trig 0 swdis
.model swdis sw vt=1.65 vh=0.05 ron=0.5 roff=1e10
Rx vcc cx {rext}
Cx cx 0 {cext} IC=3.3
Bl ql 0 V = (V(clr) < 1.0) ? 0 : ((V(trig) > 1.65) ? 3.3 : ((V(cx) > V(vcc)*(1-exp(-{k}))) ? 0 : V(qm)))
Rl ql qm 1k
Cl qm 0 1p IC=0
Bq qi 0 V = V(qm) > 1.65 ? V(vcc) : 0
Rq qi qd 20
Cqd qd 0 2p
Rq2 qd q 1
.ends
"""

# 74LVC1G08 AND gate at 3.3 V (TI SN74LVC1G08: tpd 1.0-4.0 ns at 3.3 V, 15 pF). Output 25 ohm (estimate from
# VOH 2.55 V min at -24 mA, 3 V supply).
AND2 = """
.subckt and2 a b y vcc params: td=3n
Ba x 0 V = (V(a) > 1.5 && V(b) > 1.5) ? 1 : 0
Ta x 0 xd 0 Z0=50 TD={td}
Rta xd 0 50
By yi 0 V = V(xd) > 0.5 ? V(vcc) : 0
Ry yi y 25
.ends
"""

# 74LVC1G11 3-input AND at 3.3 V (U55, U57 in the gate-permit section): same model as AND2 with a third input.
# tpd 1.2-4.1 ns at 3.3 V +/- 0.3 V, 15 pF (TI SN74LVC1G11 data sheet).
AND3 = """
.subckt and3 a b c y vcc params: td=3n
Ba x 0 V = (V(a) > 1.5 && V(b) > 1.5 && V(c) > 1.5) ? 1 : 0
Ta x 0 xd 0 Z0=50 TD={td}
Rta xd 0 50
By yi 0 V = V(xd) > 0.5 ? V(vcc) : 0
Ry yi y 25
.ends
"""

# 6N137 high-speed optocoupler (Everlight 6N137 DPC-0000120): VF 1.4 V typ / 1.8 V max at 10 mA; IFT 2.5 typ / 5 mA
# max; tPHL 35 ns typ / 75 ns max, tPLH 40 / 75 ns (RL 350 ohm, CL 15 pF); delays measured at IF = 3.75 mA.
# Output: open collector, active low (LED on -> output low). Model: diode (fitted to VF), 3.75 mA trip, pure delay,
# 20 ohm switch, 15 pF.
OPTO = """
.subckt opto ain kin out gndo params: td=40n
Vs ain an 0
Dled an kin dled
.model dled d is=1e-20 n=1.7 rs=4
Bon on 0 V = I(Vs) > 3.75m ? 1 : 0
To on 0 ond 0 Z0=50 TD={td}
Rto ond 0 50
So out gndo ond 0 swo
.model swo sw vt=0.5 vh=0.05 ron=20 roff=1e9
Co out gndo 15p
.ends
"""

# UCC27517 single-channel gate driver (TI SLUSB59): OUT = IN+ AND NOT IN-; input thresholds 2.2 V high, 1.2 V low
# (TTL, independent of VDD), hysteresis 1 V; tD1/tD2 13 ns typ, 23 ns max at 12 V; rise 8 ns, fall 7 ns (1.8 nF);
# UVLO 4.2 V rising, 3.9 V falling; output held low below UVLO; IN+ has a pull-down and IN- a pull-up inside.
# (The ground pin is called vss: ngspice treats a node named gnd as global ground, even inside a subcircuit.)
UCC = """
.subckt ucc vdd vss inp inn out params: td=13n
Rpd inp vss 200k
Rpu inn vdd 200k
Bhp hp 0 V = V(inp,vss) > 2.2 ? 1 : (V(inp,vss) < 1.2 ? 0 : V(hpm))
Rhp hp hpm 1k
Chp hpm 0 1p IC=0
Bhn hn 0 V = V(inn,vss) > 2.2 ? 1 : (V(inn,vss) < 1.2 ? 0 : V(hnm))
Rhn hn hnm 1k
Chn hnm 0 1p IC=1
Buv uv 0 V = V(vdd,vss) > 4.2 ? 1 : (V(vdd,vss) < 3.9 ? 0 : V(uvm))
Ruv uv uvm 1k
Cuv uvm 0 1p IC=0
Blg lg 0 V = (V(uvm) > 0.5 && V(hpm) > 0.5 && V(hnm) < 0.5) ? 1 : 0
Tl lg 0 lgd 0 Z0=50 TD={td}
Rtl lgd 0 50
Bo oi vss V = V(lgd) > 0.5 ? V(vdd,vss) : 0
Ro oi oo 2
Co oo vss 10p
Ro2 oo out 0.5
.ends
"""

# 2N7002 (Changjiang 2N7002, C8545): VGS(th) 1.0-2.5 V, RDS(on) 7.5 ohm max at VGS 5 V (typ ~2.5-3 ohm, estimate),
# Ciss ~25-50 pF. Level-1 model with explicit capacitances; typ: Vto 1.8 V, RDS(on) ~2.6 ohm at 5 V.
NMOS = """
.model n7002 nmos level=1 vto={vto} kp={kp}
"""


def nmos_params(corner="typ"):
    # RDS(on) ~ 1 / (kp (Vgs - Vto)) at small VDS
    if corner == "typ":
        return dict(vto=1.8, kp=1.0 / (2.6 * (5.0 - 1.8)))
    return dict(vto=2.5, kp=1.0 / (7.5 * (5.0 - 2.5)))     # worst: slow to turn on, 7.5 ohm at 5 V


def nmos_inst(name, d, g, s, corner="typ"):
    p = nmos_params(corner)
    return (f"M{name} {d} {g} {s} {s} n7002_{name}\n.model n7002_{name} nmos level=1 vto={p['vto']} kp={p['kp']:.4f}\n"
            f"C{name}gs {g} {s} 30p\nC{name}gd {g} {d} 5p\n"
            f"D{name}b {s} {d} dbody_{name}\n.model dbody_{name} d is=1e-12 n=1.5\n")


# ---- gate-permit section (design/spec.md 3a); data sheets read 2026-12-17 -------------------------------------------
# 74LVC1G123 with an output delay and all three trigger inputs, for U51 (P2: A = IN4, B = +3V3) and U52 (P3:
# A = GND, B = CLR = GATE_DRV): as MONO above, plus the A input and tpd on Q. TI SN74LVC1G123 at
# 3.3 V +/- 0.3 V, 15 pF: A or B to Q 3-11.5 ns, CLR to Q 2-8 ns, CLR trigger to Q 3-10.5 ns; tw 1.0-1.1 ms at
# Rext 10 k / Cext 0.1 uF (K 1.0-1.1); retrigger time 1.4-1.8 us even at Cext 100 uF. The discharge switch here is
# 0.5 ohm for `tdis` (model), chosen so the 1-4.3 uF timing capacitors discharge fully at each trigger.
MONOD = """
.subckt monod a b clr q vcc params: rext=249k cext=1u k=1.0 tdis=5u tpd=5n
* A and B (Schmitt inputs, as the data sheet has them) and CLR digitized, then 20 ns edge detectors, so slow edges
* trigger too. Triggers (data-sheet function table): A falling with B and CLR high; B rising with A low; CLR rising
* with A low and B high.
Bal al 0 V = V(a) > 1.65 ? 1 : (V(a) < 1.0 ? 0 : V(alm))
Ral al alm 1k
Cal alm 0 1p
Bax ax 0 V = V(alm)
Rad ax ad 1k
Cad ad 0 20p
Bbl bl 0 V = V(b) > 1.65 ? 1 : (V(b) < 1.0 ? 0 : V(blm))
Rbl bl blm 1k
Cbl blm 0 1p
Bcl cl 0 V = V(clr) > 1.55 ? 1 : (V(clr) < 1.45 ? 0 : V(clm))
Rcl cl clm 1k
Ccl clm 0 1p
Bbx bx 0 V = V(blm)
Rbd bx bd 1k
Cbd bd 0 20p
Bcx cx2 0 V = V(clm)
Rcd cx2 cd 1k
Ccd cd 0 20p
Bedge e 0 V = ((V(alm) < 0.5 && V(ad) > 0.55 && V(blm) > 0.5 && V(clm) > 0.5) || (V(blm) > 0.5 && V(bd) < 0.45 && V(alm) < 0.5) || (V(clm) > 0.5 && V(cd) < 0.45 && V(blm) > 0.5 && V(alm) < 0.5)) ? 1 : 0
* stretch each trigger to about tdis: the discharge of Cext (model)
Vhi vh 0 3.3
Sch vh sx e 0 swch
.model swch sw vt=0.5 vh=0.1 ron=1 roff=1e10
Csx sx 0 1n
Rsx sx 0 {tdis/(0.6931*1e-9)}
Btrig trig 0 V = V(sx) > 1.65 ? 3.3 : 0
Sdis cx 0 trig 0 swdis
.model swdis sw vt=1.65 vh=0.05 ron=0.5 roff=1e10
Rx vcc cx {rext}
Cx cx 0 {cext}
Bl ql 0 V = (V(clm) < 0.5) ? 0 : ((V(trig) > 1.65) ? 3.3 : ((V(cx) > V(vcc)*(1-exp(-{k}))) ? 0 : V(qm)))
Rl ql qm 1k
Cl qm 0 1p
Bx x 0 V = V(qm) > 1.65 ? 1 : 0
Tx x 0 xd 0 Z0=50 TD={tpd}
Rtx xd 0 50
Bq qi 0 V = V(xd) > 0.5 ? V(vcc) : 0
Rq qi q 25
.ends
"""

# 74LVC3G14 Schmitt inverter (U53). TI SN74LVC3G14 at VCC 3 V: VT+ 1.3-2.2 V, VT- 0.6-1.3 V, hysteresis 0.4-1.1 V;
# tpd 2.3-5.4 ns at 3.3 V +/- 0.3 V (data sheet).
SINV = """
.subckt sinv a y vcc params: vtp=1.6 vtn=0.9 td=4n
Bh h 0 V = V(a) > {vtp} ? 0 : (V(a) < {vtn} ? 1 : V(hm))
Rh h hm 1k
Chm hm 0 1p
Bx x 0 V = V(hm) > 0.5 ? 1 : 0
Tx x 0 xd 0 Z0=50 TD={td}
Rtx xd 0 50
By yi 0 V = V(xd) > 0.5 ? V(vcc) : 0
Ry yi y 25
.ends
"""

# 74LVC1G175 D flip-flop with asynchronous clear (U56, the permit latch). TI SN74LVC1G175 at 3.3 V +/- 0.3 V: tpd CLK
# to Q 1.4-4.6 ns, CLR to Q 1.2-4.3 ns; setup 2 ns, hold 0.5 ns, CLR recovery 0.5 ns (data sheet). Model: D is taken
# during the ~3 ns after each CLK rising edge; CLR low forces the state to 0 at once; one output delay `td`.
DFF = """
.subckt dff d clk clr q vcc params: td=4.6n
Rck clk ckd 1k
Cck ckd 0 5p
Bs s 0 V = (V(clr) < 1.5) ? 0 : ((V(clk) > 1.65 && V(ckd) < 1.55) ? (V(d) > 1.5 ? 1 : 0) : V(sm))
Rs s sm 1k
Csm sm 0 0.1p
Bx x 0 V = V(sm) > 0.5 ? 1 : 0
Tx x 0 xd 0 Z0=50 TD={td}
Rtx xd 0 50
Bq qi 0 V = V(xd) > 0.5 ? V(vcc) : 0
Rq qi q 25
.ends
"""

# 74LVC1G02 NOR (U50): tpd about 1-4 ns at 3.3 V (estimate: same family and package as the 74LVC1G08).
NOR2 = """
.subckt nor2 a b y vcc params: td=3n
Ba x 0 V = (V(a) > 1.5 || V(b) > 1.5) ? 0 : 1
Ta x 0 xd 0 Z0=50 TD={td}
Rta xd 0 50
By yi 0 V = V(xd) > 0.5 ? V(vcc) : 0
Ry yi y 25
.ends
"""

# EL357N phototransistor optocoupler (U41, U42, U44 on the status inputs), collector pulled up by 10 k to +3V3.
# Everlight EL357N: tr 3 us typ / 18 us max, tf 4 us typ / 18 us max at VCE 2 V, IC 2 mA, RL 100 ohm (data sheet).
# With a 10 k pull-up the transistor saturates deeply (4-8 mA of LED current, 0.33 mA of collector current), so it
# turns off much more slowly than in the data sheet's test: the model is a pure delay, `ton` after the LED lights and
# `toff` after it goes dark (typ 5 us / 40 us, slow 20 us / 200 us: estimates), then a 200 ohm switch and 20 pF
# (estimates). `led` is a logic node: 1 = the LED is lit.
EL357 = """
.subckt el357 led out params: ton=5u toff=40u
Bl x 0 V = V(led) > 0.5 ? 1 : 0
T1 x 0 x1 0 Z0=50 TD={ton}
R1 x1 0 50
T2 x 0 x2 0 Z0=50 TD={toff}
R2 x2 0 50
Bon on 0 V = (V(x1) > 0.5 || V(x2) > 0.5) ? 1 : 0
Ssw out 0 on 0 swel
.model swel sw vt=0.5 vh=0.1 ron=200 roff=1e9
Cout out 0 20p
.ends
"""
