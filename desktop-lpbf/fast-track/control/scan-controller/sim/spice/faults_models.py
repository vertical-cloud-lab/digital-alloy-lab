"""Per-pin behavioral models for the single-fault simulation of the gate chain (issue 551, faults.py).

These follow models.py (same data sheets, same timing structure), with four changes so a solder fault is a plain
netlist edit:
- every package pin is a subcircuit port, including VCC and GND, so a bridge or an open can land on any pin;
- input thresholds scale with the part's own supply, V(vcc, vss) / 3.3 V, and every LVC input threshold is the global
  parameter `vth` (1.5 V nominal; the indeterminate reruns use 0.81 V and 1.99 V, just inside the LVC data sheets'
  V_IL 0.8 V and V_IH 2.0 V at 3.3 V);
- outputs are two behavioral conductances, to the part's own VCC and GND pins, so two outputs bridged together settle
  where their drives balance. LVC at 3.3 V: 37.5 ohm high (V_OH 2.4 V at -24 mA), 23 ohm low (V_OL 0.55 V at 24 mA)
  (data sheet minimums, TI SN74LVC1G08/11/02/123/175, SN74LVC3G14; used as resistances: model);
- LVC inputs carry the clamp diode to GND that the data sheets' I_IK rating implies, and no diode to VCC (5 V tolerant
  inputs, I_off outputs) (data sheet).
"""

LVC_COMMON = """
.model dcl d is=1e-14 n=1.0
"""

# LVC output stage: xd is the delayed logic state (0..1); below about 1 V of supply both halves turn off (I_off: an
# unpowered LVC output is high impedance, data sheet).
_OUT = """Bh{n} vcc {y} I = min(1,max(0,(V(vcc,vss)-0.8)/0.4))*V(xd{n})*(V(vcc)-V({y}))/{{rhi}}
Bl{n} {y} vss I = min(1,max(0,(V(vcc,vss)-0.8)/0.4))*(1-V(xd{n}))*(V({y})-V(vss))/{{rlo}}
C{n}y {y} vss 2p
"""

_THR = "({vth}*V(vcc,vss)/3.3)"


def _inp(name):
    return f"C{name}i {name} vss 3p\nD{name}c vss {name} dcl\n"


def _gate(sub, pins, expr):
    """A one-output LVC gate: pins is the port list in package order; expr uses V(a,vss) etc."""
    ins = [p for p in pins if p not in ("vss", "vcc", "y")]
    t = f".subckt {sub} {' '.join(pins)}\n" + "".join(_inp(i) for i in ins)
    t += f"Bx x 0 V = (V(vcc,vss) > 1.0 && ({expr})) ? 1 : 0\nRx x xd 1k\nCx xd 0 2p\n"
    t += _OUT.format(n="", y="y") + ".ends\n"
    return t


def H(p):
    return f"(V({p},vss) > {_THR})"


LVC08 = _gate("lvc08", ["a", "b", "vss", "y", "vcc"], f"{H('a')} && {H('b')}")            # 1 A 2 B 3 GND 4 Y 5 VCC
LVC02 = _gate("lvc02", ["a", "b", "vss", "y", "vcc"], f"!({H('a')} || {H('b')})")         # NOR, same pinout
LVC11 = _gate("lvc11", ["a", "vss", "b", "y", "vcc", "c"], f"{H('a')} && {H('b')} && {H('c')}")  # 1 A 2 GND 3 B 4 Y 5 VCC 6 C

# 74LVC1G175 (1 CLK 2 GND 3 D 4 Q 5 VCC 6 CLR): D taken on CLK's rising edge (a 5 ns window), CLR low clears at once.
# Below 1 V of supply the state holds its initial value: the part has no power-on reset (data sheet), so the decks
# start it SET (worst case) with .ic.
LVC175 = (".subckt lvc175 clk vss d q vcc clr\n" + _inp("clk") + _inp("d") + _inp("clr") +
          f"Bck ckl 0 V = {H('clk')} ? 1 : 0\nRck ckl ckd 1k\nCck ckd 0 5p\n"
          f"Bs s 0 V = (V(vcc,vss) < 1.0) ? (V(sm) > 0.5 ? 1 : 0) : (!{H('clr')} ? 0 : ((V(ckl) > 0.5 && V(ckd) < 0.5) ? "
          f"({H('d')} ? 1 : 0) : (V(sm) > 0.5 ? 1 : 0)))\nRs s sm 1k\nCsm sm 0 0.1p\n"
          "Bx x 0 V = (V(vcc,vss) > 1.0 && V(sm) > 0.5) ? 1 : 0\nRx x xd 1k\nCx xd 0 2p\n" +
          _OUT.format(n="", y="q") + ".ends\n")

# 74LVC3G14 (1 1A 2 3Y 3 2A 4 GND 5 2Y 6 3A 7 1Y 8 VCC): Schmitt inverters. VT+ 1.6 V, VT- 0.9 V at 3.3 V nominal
# (data sheet ranges 1.3-2.2 V and 0.6-1.3 V), both scaled with vth/1.5 in the reruns.
def _sch(a, y, n):
    return (f"Bs{n} h{n} 0 V = V({a},vss) > 1.6/1.5*{_THR} ? 0 : (V({a},vss) < 0.9/1.5*{_THR} ? 1 : (V(hm{n}) > 0.5 ? 1 : 0))\n"
            f"Rh{n} h{n} hm{n} 1k\nChm{n} hm{n} 0 1p\n"
            f"Bx{n} x{n} 0 V = (V(vcc,vss) > 1.0 && V(hm{n}) > 0.5) ? 1 : 0\nRx{n} x{n} xd{n} 1k\nCx{n} xd{n} 0 2p\n"
            + _OUT.format(n=n, y=y))


LVC3G14 = (".subckt lvc3g14 a1 y3 a2 vss y2 a3 y1 vcc\n" + _inp("a1") + _inp("a2") + _inp("a3") +
           _sch("a1", "y1", "1") + _sch("a2", "y2", "2") + _sch("a3", "y3", "3") + ".ends\n")

# 74LVC1G123 (1 A 2 B 3 CLR 4 GND 5 Q 6 CEXT 7 REXT/CEXT 8 VCC): as models.py MONOD. A and B Schmitt, CLR plain; the
# three triggers of the data sheet's function table (each edge opens a window `tdis` long); a trigger discharges
# REXT/CEXT for about `tdis`, then Q stays
# high until REXT/CEXT charges to VCC (1 - exp(-K)), so tw = K R C. CEXT is the timing capacitor's ground return
# inside the part (estimate: 1 ohm to GND). Q starts low (the data sheets' power-up reset).
def _sdig(p, n):
    return (f"B{n}l {n}l 0 V = V({p},vss) > 1.6/1.5*{_THR} ? 1 : (V({p},vss) < 0.9/1.5*{_THR} ? 0 : (V({n}m) > 0.5 ? 1 : 0))\n"
            f"R{n}l {n}l {n}m 1k\nC{n}m {n}m 0 1p\nR{n}d {n}m {n}d 1k\nC{n}d {n}d 0 {{tdis/0.6931/1k}}\n")


LVC123 = (".subckt lvc123 a b clr vss q cext rcx vcc params: k=1.0 tdis=100n\n" + _inp("a") + _inp("b") + _inp("clr") +
          _sdig("a", "a") + _sdig("b", "b") +
          f"Bcl cl 0 V = {H('clr')} ? 1 : 0\nRcl cl clm 1k\nCcl clm 0 1p\nRcd clm cd 1k\nCcd cd 0 {{tdis/0.6931/1k}}\n"
          "Btr trig 0 V = (V(vcc,vss) > 1.0) && ((V(am) < 0.5 && V(ad) > 0.5 && V(bm) > 0.5 && V(clm) > 0.5) || "
          "(V(bm) > 0.5 && V(bd) < 0.5 && V(am) < 0.5 && V(clm) > 0.5) || "
          "(V(clm) > 0.5 && V(cd) < 0.5 && V(bm) > 0.5 && V(am) < 0.5)) ? 1 : 0\n"
          "Rtr trig trigd 1k\nCtr trigd 0 2p\n"
          "Bdis rcx cext I = V(trigd)*V(rcx,cext)/5\n"
          "Rcx cext vss 1\nCrcx rcx vss 5p\n"
          "Bql ql 0 V = (V(vcc,vss) < 1.0 || V(clm) < 0.5) ? 0 : (V(trigd) > 0.5 ? 1 : "
          "((V(rcx,vss) > V(vcc,vss)*(1-exp(-{k}))) ? 0 : (V(qm) > 0.5 ? 1 : 0)))\n"
          "Rl ql qm 1k\nCl qm 0 1p\n"
          "Bx x 0 V = V(qm) > 0.5 ? 1 : 0\nRx x xd 1k\nCx xd 0 5p\n" + _OUT.format(n="", y="q") + ".ends\n")

# 6N137 (1 NC 2 anode 3 cathode 4 NC 5 GND 6 VO 7 VE 8 VCC), as models.py OPTO: LED fitted to V_F (1.8 V maximum at
# 10 mA); output on above the LED current `ift` (3.75 mA nominal; data sheet I_FT 2.5 typ, 5 mA max; the reruns use
# 1 mA and 5 mA), open collector, 20 ohm; needs VCC above 4 V and VE high (VE has a pull-up inside: an open VE
# enables, data sheet truth table; 10 k is an estimate). 40 ns delay.
OPTO6N137 = """.subckt o6n137 nc1 an ka nc4 vss vo ve vcc
Rnc1 nc1 0 1e9
Rnc4 nc4 0 1e9
Vs an anx 0
Dled anx ka dled6
.model dled6 d is=1e-20 n=1.7 rs=4
Rve vcc ve 10k
Bon on 0 V = (I(Vs) > {ift} && V(vcc,vss) > 4.0 && V(ve,vss) > 2.0) ? 1 : 0
Ron on ond 1k
Cond ond 0 40p
Bo vo vss I = V(ond)*V(vo,vss)/20
Co vo vss 15p
.ends
"""

# UCC27517 (1 VDD 2 GND 3 IN+ 4 IN- 5 OUT), as models.py UCC: OUT = IN+ AND NOT IN-, TTL thresholds 2.2 / 1.2 V with
# hysteresis (data sheet), IN+ pulled down and IN- pulled up inside (200 k, estimate), UVLO 4.2 / 3.9 V. Output
# 2 ohm high, 1 ohm low (estimate from its 4 A peak drive).
UCC = """.subckt ucc vdd vss inp inn out
Rpd inp vss 200k
Rpu inn vdd 200k
Bhp hp 0 V = V(inp,vss) > {uvh} ? 1 : (V(inp,vss) < {uvl} ? 0 : (V(hpm) > 0.5 ? 1 : 0))
Rhp hp hpm 1k
Chp hpm 0 1p
Bhn hn 0 V = V(inn,vss) > {uvh} ? 1 : (V(inn,vss) < {uvl} ? 0 : (V(hnm) > 0.5 ? 1 : 0))
Rhn hn hnm 1k
Chn hnm 0 1p
Buv uv 0 V = V(vdd,vss) > 4.2 ? 1 : (V(vdd,vss) < 3.9 ? 0 : (V(uvm) > 0.5 ? 1 : 0))
Ruv uv uvm 1k
Cuv uvm 0 1p
Blg lg 0 V = (V(uvm) > 0.5 && V(hpm) > 0.5 && V(hnm) < 0.5) ? 1 : 0
Rlg lg lgd 1k
Clg lgd 0 13p
Bh vdd out I = V(lgd)*(V(vdd)-V(out))/2
Bl out vss I = (1-V(lgd))*(V(out)-V(vss))/1
Co out vss 10p
.ends
"""

# EL357N (1 anode 2 cathode 3 emitter 4 collector): LED (1.2 V at 5 mA, data sheet typ), transistor on above 1 mA
# of LED current (CTR >= 50 %, collector pulled up by 10 k: estimate), on and off after `ton` / `toff` (time-scaled
# in faults.py), 200 ohm.
EL357 = """.subckt el357 an ka em col params: ton=0.25u toff=2u
Vs an anx 0
Dled anx ka dledel
.model dledel d is=1e-21 n=1.6
Bl x 0 V = I(Vs) > 1m ? 1 : 0
R1 x x1 1k
C1 x1 0 {ton/0.6931/1k}
R2 x x2 1k
C2 x2 0 {toff/0.6931/1k}
Bon on 0 V = (V(x1) > 0.5 || V(x2) > 0.5) ? 1 : 0
Ron on ond 1k
Cond ond 0 1p
Bo col em I = V(ond)*V(col,em)/200
Cout col em 20p
.ends
"""

# indicator LEDs: KENTO KT-0603R / KT-0603Y about 2.0 V and KT-0603G 3.1 V at 5 mA (data sheet typ), n = 2 (model)
LEDS = """.model led_red d is=4.5e-19 n=2.0
.model led_yel d is=1.0e-19 n=2.0
.model led_grn d is=4.5e-29 n=2.0
"""

ALL = LVC_COMMON + LVC08 + LVC02 + LVC11 + LVC175 + LVC3G14 + LVC123 + OPTO6N137 + UCC + EL357 + LEDS
