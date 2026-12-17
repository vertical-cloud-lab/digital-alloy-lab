"""Behavioral ngspice models shared by the gate/watchdog and laser-output simulations (issue 551).

Each model takes its numbers from the data sheet named in its comment (read 2026-12-17); where a data sheet gives no
figure, the value is marked as an estimate.
"""

# 74LVC1G123 retriggerable monostable (TI SN74LVC1G123 SCES586E; Nexperia 74LVC1G123): A tied low, B rising edge
# triggers (and retriggers). tw = K x Rext x Cext. TI's table: Rext 10 k, Cext 0.01 uF -> 100 us typ, 110 us max at
# 3.3 V (K 1.0-1.1); TI Fig. 5-6: K ~1.2 at Cext 1000 pF, ~1.1 at 0.01 uF, ~1.0 at 0.1 uF. Model: the trigger
# discharges Cext through a 0.5 ohm switch for `tdis`, then Cext charges through Rext; Q falls when it reaches
# VCC x (1 - exp(-K)). Q comes up low at power-up (TI: glitch-free power-up reset) and CLR low forces Q low.
MONO = """
.subckt mono b clr q vcc params: rext=30.1k cext=1n k=1.2 tdis=30n
Rbd b bd 1k
Cbd bd 0 {tdis/1k}
Btrig trig 0 V = (V(b) > 1.65 && V(bd) < 1.55) ? 3.3 : 0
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
