"""R05 recompute: bed heater power, warm-up, 24 V supply, 120 V circuit load, laser heat.
Self-contained. Every number in result.md is printed here. Low/expected/high = the
low-loss / expected / high-loss parameter sets (for loads: low/expected/high load)."""
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp

SIG = 5.670374e-8
K = 273.15
# ---------------- geometry (from the brief) ----------------
mm = 1e-3
blk_vol = (136*91*40 - 112.2*51.2*40) * mm**3
pln_vol = 112*51*24 * mm**3
plt_vol = 112*51*6 * mm**3
RHO = 2700.0
m_blk, m_pln, m_plt = RHO*blk_vol, RHO*pln_vol, RHO*plt_vol
A_plate = 0.112*0.051
A_blk_top = 0.136*0.091 - A_plate          # annulus around plate/platen
A_blk_side = 2*(0.136+0.091)*0.040
A_blk_bot = A_blk_top
A_pln_bot = A_plate
A_box = 2*(0.4064*0.3048 + 0.4064*0.2032 + 0.3048*0.2032)
def cp_al(T):   # 6061, J/kg/K, T in C: ~896 at 25 C rising ~0.46 J/kg/K per K (ASM / Touloukian, approx)
    return 896.0 + 0.46*(T-25.0)
CP_SS, RHO_SS = 500.0, 8000.0

# ---------------- argon properties (ideal gas, power-law fits to NIST/Kadoya) ----------------
def ar(T):  # T in K
    rho = 101325*39.948e-3/(8.314*T)
    k = 0.0177*(T/300)**0.79
    mu = 2.27e-5*(T/300)**0.83
    cp = 520.3
    return rho, k, mu, cp
def h_vertical(Ts, Ta, L):
    Tf = (Ts+Ta)/2+K; rho,k,mu,cp = ar(Tf); nu=mu/rho; Pr=mu*cp/k; al=nu/Pr
    Ra = 9.81*(1/Tf)*abs(Ts-Ta)*L**3/(nu*al)
    Nu = (0.825+0.387*Ra**(1/6)/(1+(0.492/Pr)**(9/16))**(8/27))**2
    return Nu*k/L
def h_top(Ts, Ta, L):   # hot horizontal plate facing up
    Tf = (Ts+Ta)/2+K; rho,k,mu,cp = ar(Tf); nu=mu/rho; Pr=mu*cp/k; al=nu/Pr
    Ra = 9.81*(1/Tf)*abs(Ts-Ta)*L**3/(nu*al)
    Nu = 0.54*Ra**0.25 if Ra<1e7 else 0.15*Ra**(1/3)
    return Nu*k/L
def h_flatplate_forced(U, L, Tf_C):
    Tf=Tf_C+K; rho,k,mu,cp=ar(Tf); Re=rho*U*L/mu; Pr=mu*cp/k
    Nu = 0.664*Re**0.5*Pr**(1/3) if Re<5e5 else 0.037*Re**0.8*Pr**(1/3)
    return Nu*k/L, Re

# ---------------- parameter sets ----------------
# macor standoffs: k=1.46 W/m/K (Corning Macor datasheet, 25 C; ~1.5-1.7 at 200 C)
def Gcyl(k, d, L, n): return n*k*np.pi*d**2/4/L
P = {
 'low':  dict(eps=0.10, hf_plate=10., f_blk=0.0, nat=0.7, shield_eps=0.10, G_so=Gcyl(1.46,6e-3,15e-3,4),
              G_mount=0.0, G_leads=0.01, h_ext=4.5, hc=3000., t_box=0.006),
 'exp':  dict(eps=0.20, hf_plate=18., f_blk=0.25, nat=1.0, shield_eps=0.30, G_so=Gcyl(1.46,10e-3,10e-3,4),
              G_mount=Gcyl(16.,4e-3,20e-3,4), G_leads=0.02, h_ext=6.5, hc=800., t_box=0.003),
 'high': dict(eps=0.50, hf_plate=40., f_blk=0.6, nat=1.3, shield_eps=0.60, G_so=Gcyl(1.46,10e-3,10e-3,4),
              G_mount=Gcyl(16.,6e-3,15e-3,4), G_leads=0.04, h_ext=9.0, hc=300., t_box=0.002),
}
T_ROOM = 22.0
EPS_BOX = 0.35
GAP_BOT = 10e-3   # block-to-shield and shield-to-deck gas gap ~ standoff height

def h_rad(eps_eff, T1, T2):
    a, b = T1+K, T2+K
    return eps_eff*SIG*(a*a+b*b)*(a+b)

def h_bottom(T, Tw, p):
    """Series: bed -> floating shield -> deck (at box-wall temp). gas conduction + radiation per leg."""
    Ts = (T+Tw)/2
    kg = ar((T+Tw)/2+K)[1]
    e1 = 1/(1/p['eps']+1/p['shield_eps']-1)
    e2 = 1/(1/p['shield_eps']+1/0.3-1)
    h1 = h_rad(e1, T, Ts)+kg/GAP_BOT
    h2 = h_rad(e2, Ts, Tw)+kg/GAP_BOT
    return 1/(1/h1+1/h2)

def eps_eff_box(eps_b):  # small body in large enclosure, but enclosure is 0.55 m2 vs 0.03 m2
    return 1/(1/eps_b + (0.03/A_box)*(1/EPS_BOX-1))

def node_losses(Tb, Tp, Tl, Tw, p, flow):
    """returns dict of watts lost by each node to the box/sink (not interior couplings)."""
    ee = eps_eff_box(p['eps'])
    Ta = Tw  # gas in box ~ wall temperature (it is recirculated through the 25 L box)
    hf_b = p['hf_plate']*p['f_blk'] if flow else 0.0
    hf_p = p['hf_plate'] if flow else 0.0
    comb = lambda hn, hf: (hn**3+hf**3)**(1/3)
    hn_top_b = p['nat']*h_top(Tb, Ta, 0.0545)
    hn_side = p['nat']*h_vertical(Tb, Ta, 0.040)
    hn_top_p = p['nat']*h_top(Tl, Ta, 0.035)
    out = {}
    out['block top conv'] = comb(hn_top_b, hf_b)*A_blk_top*(Tb-Ta)
    out['block top rad']  = h_rad(ee, Tb, Tw)*A_blk_top*(Tb-Tw)
    out['block side conv']= comb(hn_side, hf_b)*A_blk_side*(Tb-Ta)
    out['block side rad'] = h_rad(ee, Tb, Tw)*A_blk_side*(Tb-Tw)
    out['block bottom (shield)'] = h_bottom(Tb, Tw, p)*A_blk_bot*(Tb-Tw)
    out['plate top conv'] = comb(hn_top_p, hf_p)*A_plate*(Tl-Ta)
    out['plate top rad']  = h_rad(ee, Tl, Tw)*A_plate*(Tl-Tw)
    out['platen bottom (shield)'] = h_bottom(Tp, Tw, p)*A_pln_bot*(Tp-Tw)
    out['Macor standoffs'] = p['G_so']*(Tb-Tw)
    out['platen mount'] = p['G_mount']*(Tp-Tw)
    out['heater leads/TCs'] = p['G_leads']*(Tb-Tw)
    return out

def steady(p, flow, T=200.0):
    def f(Tw):
        return sum(node_losses(T,T,T,Tw,p,flow).values()) - p['h_ext']*A_box*(Tw-T_ROOM)
    Tw = brentq(f, T_ROOM, 150)
    d = node_losses(T,T,T,Tw,p,flow)
    return sum(d.values()), Tw, d

def total_loss_at(T, p, flow):
    Tw = brentq(lambda Tw: sum(node_losses(T,T,T,Tw,p,flow).values())-p['h_ext']*A_box*(Tw-T_ROOM), T_ROOM, 200)
    return sum(node_losses(T,T,T,Tw,p,flow).values())

print("=== masses and heat capacity ===")
print(f"block {m_blk*1e3:.0f} g, platen {m_pln*1e3:.0f} g, plate {m_plt*1e3:.0f} g, total {(m_blk+m_pln+m_plt)*1e3:.0f} g")
E = sum(m*(cp_al(110.0))*180 for m in (m_blk,m_pln,m_plt))
print(f"sensible energy 20->200 C (cp at 110 C mean {cp_al(110):.0f}): {E/1e3:.0f} kJ; heat capacity at 200 C {sum((m_blk,m_pln,m_plt))*cp_al(200):.0f} J/K")
print(f"box area {A_box:.3f} m2; box gas volume {0.4064*0.3048*0.2032*1e3:.1f} L")
print(f"argon flow velocity from 120x4 mm slot: {86/60/1000/(0.120*0.004):.2f} m/s; mass flow {86/60/1000*1.62*1e3:.2f} g/s -> {86/60/1000*1.62*520:.2f} W/K")
hf, Re = h_flatplate_forced(2.99, 0.112, 60)
print(f"flat-plate forced h at 3 m/s over 112 mm: {hf:.1f} W/m2K (Re {Re:.0f}); natural vertical h at dT=178: {h_vertical(200,22,0.04):.1f}; top {h_top(200,22,0.0545):.1f}")

print("\n=== Q1: steady-state heater power at 200 C ===")
SS = {}
for name in ('low','exp','high'):
    for flow in (False, True):
        Q, Tw, d = steady(P[name], flow)
        SS[(name,flow)] = Q
        print(f"{name:5s} flow={'on ' if flow else 'off'}: {Q:6.1f} W, box wall {Tw:5.1f} C")
for name in ('exp',):
    for flow in (False, True):
        Q,Tw,d = steady(P[name], flow)
        print(f"  breakdown {name} flow={'on' if flow else 'off'}:")
        for k_,v in d.items(): print(f"     {k_:26s} {v:6.1f} W")
G_so = {n:P[n]['G_so'] for n in P}; G_m={n:P[n]['G_mount'] for n in P}
print("standoff G (W/K):", {n:round(v,3) for n,v in G_so.items()}, " mount G:", {n:round(v,3) for n,v in G_m.items()})
print("gas heating by flow, expected: plate-top flow loss/(m cp) K rise =",
      round((SS[('exp',True)]-SS[('exp',False)])/(86/60/1000*1.62*520),1), "K (upper bound check, all extra loss into gas)")
print("duty of 400 W heaters at hold (exp):", f"{SS[('exp',False)]/400:.2f} off, {SS[('exp',True)]/400:.2f} on")

print("\n=== Q2: warm-up with all heaters ===")
def warmup(p, Ptot=400.0, flow=False, band=3.0, tmax=9000):
    Cw = A_box*p['t_box']*RHO_SS*CP_SS
    k_ar_gap = lambda T: ar(T+K)[1]
    A_side_pln = 2*(0.112+0.051)*0.024
    A_side_plt = 2*(0.112+0.051)*0.006
    def rhs(t, y):
        Tb,Tp,Tl,Tw = y
        Pb = np.clip(Ptot/2*(200-Tb)/band, 0, Ptot/2)
        Pp = np.clip(Ptot/2*(200-Tp)/band, 0, Ptot/2)
        kg = k_ar_gap((Tb+Tp)/2)
        rg = h_rad(0.5*p['eps'], Tb, Tp)  # two parallel Al surfaces, eps_eff ~ eps/2
        Gbp = (kg/1e-4 + rg)*A_side_pln
        Gbl = (kg/1e-4 + rg)*A_side_plt
        Gpl = p['hc']*A_plate
        L = node_losses(Tb,Tp,Tl,Tw,p,flow)
        Lb = sum(v for k_,v in L.items() if k_.startswith('block') or k_ in ('Macor standoffs','heater leads/TCs'))
        Lp = L['platen bottom (shield)']+L['platen mount']
        Ll = L['plate top conv']+L['plate top rad']
        dTb = (Pb - Lb - Gbp*(Tb-Tp) - Gbl*(Tb-Tl))/(m_blk*cp_al(Tb))
        dTp = (Pp - Lp + Gbp*(Tb-Tp) - Gpl*(Tp-Tl))/(m_pln*cp_al(Tp))
        dTl = (-Ll + Gbl*(Tb-Tl) + Gpl*(Tp-Tl))/(m_plt*cp_al(Tl))
        dTw = (Lb+Lp+Ll - p['h_ext']*A_box*(Tw-T_ROOM))/Cw
        return [dTb,dTp,dTl,dTw]
    ts = np.arange(0, tmax, 2.0)
    s = solve_ivp(rhs, (0,tmax), [T_ROOM]*4, t_eval=ts, max_step=5.0, rtol=1e-6)
    return s.t, s.y
def tcross(t, y, lvl):
    i = np.argmax(y>=lvl)
    return t[i]/60 if y[i]>=lvl else np.nan
WU = {}
for name in ('low','exp','high'):
    for Ptot, lab in ((400.,'400 W'),(306.,'350 W supply in current limit (306 W)'),(350.,'350 W delivered')):
        for flow in (False,):
            t,y = warmup(P[name], Ptot, flow)
            r = dict(block195=tcross(t,y[0],195), platen195=tcross(t,y[1],195), plate195=tcross(t,y[2],195),
                     plate198=tcross(t,y[2],198), plate200=tcross(t,y[2],199.9), Tw=y[3][-1], plfinal=y[2][-1], pnfinal=y[1][-1], bfinal=y[0][-1])
            WU[(name,Ptot)] = r
            print(f"{name:5s} {lab:40s}: block195 {r['block195']:5.1f} min, platen195 {r['platen195']:5.1f}, plate195 {r['plate195']:5.1f}, plate198 {r['plate198']:5.1f}, plate200 {r['plate200']:5.1f} min; box wall {r['Tw']:.0f} C; finals block/platen/plate {r['bfinal']:.1f}/{r['pnfinal']:.1f}/{r['plfinal']:.1f} C (flow off, 150 min)")
t,y = warmup(P['exp'],400.,True)
print(f"exp, flow ON during warm-up: plate195 {tcross(t,y[2],195):.1f} min, plate198 {tcross(t,y[2],198):.1f} min")
print("ideal (no loss) times, 200 W each group:  block", round(m_blk*cp_al(110)*180/200/60,1),"min, platen+plate", round((m_pln+m_plt)*cp_al(110)*180/200/60,1),"min")

print("\n=== Q3: DC heater current and supply size ===")
for lab,P_ in (('low (-5%)',380.),('expected',400.),('high (+10%)',440.)):
    print(f"{lab:12s}: {P_:.0f} W, {P_/24:.1f} A at 24 V; supply for 80% continuous loading: {P_/0.8:.0f} W; for 25% margin {P_*1.25:.0f} W")
print(f"350 W supply covers {350/400*100:.0f}% of nominal; 600 W covers {600/400*100:.0f}% (loading {400/600*100:.0f}%, high case {440/600*100:.0f}%)")
print(f"350 W supply: current limit {350/24:.1f} A; into fixed 1.44 ohm load P=I^2R = {(350/24)**2*(24**2/400):.0f} W")
print(f"350 W supply with 440 W heaters: loading {440/350*100:.0f}% -> overload")

print("\n=== Q4: 120 V circuit load ===")
# (name, stated W, eff, PF) per scenario
loads = {
 'low':  [('heater supply',400,.94,.99),('PC+scan card',400,1,.98),('+/-15 V',200,1,.95),('24 V control',140,1,.97),('48 V stages',70,1,.9),('Pi',27,1,.65),('monitor',15,1,.65)],
 'exp':  [('heater supply',400,.91,.95),('PC+scan card',400,.88,.95),('+/-15 V',200,.85,.70),('24 V control',140,.89,.90),('48 V stages',70,.87,.60),('Pi',27,.82,.55),('monitor',15,.80,.55)],
 'high': [('heater supply',440,.88,.75),('PC+scan card',400,.82,.90),('+/-15 V',200,.75,.55),('24 V control',140,.85,.55),('48 V stages',70,.82,.50),('Pi',27,.78,.50),('monitor',15,.75,.50)],
}
inrush = {'low':[30,25,15,20,10,5,3], 'exp':[45,40,30,30,20,10,5], 'high':[65,60,60,50,40,20,10]}
for sc in ('low','exp','high'):
    Wt=0; VA=0; Pq=0; Qq=0
    for (n,w,e,pf) in loads[sc]:
        ac = w/e; s = ac/pf; Wt+=ac; VA+=s; Pq+=ac; Qq+=np.sqrt(max(s*s-ac*ac,0))
    Vec = np.hypot(Pq,Qq)  # same-sign reactive (all inductive/capacitive-dist) worst case = arithmetic VA; vector sum of phasors with all at same angle sign
    print(f"{sc:5s}: real {Wt:6.0f} W; arithmetic apparent {VA:6.0f} VA -> {VA/120:5.2f} A at 120 V, {VA/108:5.2f} A at 108 V; real-only current {Wt/120:5.2f} A; NEC 16 A = {16*120} VA")
    print("      heater supply AC share:", f"{loads[sc][0][1]/loads[sc][0][2]:.0f} W, {loads[sc][0][1]/loads[sc][0][2]/loads[sc][0][3]/120:.1f} A")
    print(f"      simultaneous inrush if switched together: {sum(inrush[sc])} A peak (ms)")
# hold state with heaters at expected hold power
hold = SS[('exp',False)]
Wt=sum(w/e for (n,w,e,pf) in loads['exp'][1:]) + hold/.91
print(f"expected, heaters in hold ({hold:.0f} W): AC real {Wt:.0f} W")
# without the heater, the other loads
Wo=sum(w/e for (n,w,e,pf) in loads['exp'][1:]); VAo=sum(w/e/pf for (n,w,e,pf) in loads['exp'][1:])
print(f"non-heater loads, expected: {Wo:.0f} W, {VAo:.0f} VA, {VAo/120:.1f} A -> headroom to 16 A: {16-VAo/120:.1f} A = {(16*120-VAo):.0f} VA")
print(f"largest 24 V supply that fits (expected loads, PF .95, eff .91): {(16*120-VAo)*.95*.91:.0f} W DC output")

print("\n=== Q5: laser heat into the bed ===")
Pl = {'low':0.3*255*0.8, 'exp':0.45*330*0.8, 'high':0.6*400*0.8}
print("average absorbed (W):", {k_:round(v) for k_,v in Pl.items()})
for ln, loss in (('low laser / high loss','high'),('exp / exp','exp'),('high laser / low loss','low')):
    lk = {'low laser / high loss':'low','exp / exp':'exp','high laser / low loss':'high'}[ln]
    Q = SS[(loss,True)]
    ex = Pl[lk]-Q
    # temperature of bed (all heaters off) where loss = laser power
    f = lambda T: total_loss_at(T, P[loss], True)-Pl[lk]
    try: Teq = brentq(f, 30, 600)
    except ValueError: Teq=np.nan
    C = sum(m*cp_al(200) for m in (m_blk,m_pln,m_plt))
    print(f"{ln:22s}: laser {Pl[lk]:5.0f} W vs loss {Q:5.0f} W (flow on): excess {ex:+6.0f} W; rise rate {ex/C*60:5.2f} K/min; 20 K in {20/(max(ex,1e-9)/C)/60:6.1f} min; bed-with-heaters-off equilibrium {Teq:5.0f} C; duty that balances {min(Q/(Pl[lk]/0.8),1)*100:4.0f}% of absorbed-at-100%-duty")
print("heater power still needed with laser at expected during build:", f"{max(SS[('exp',True)]-Pl['exp'],0):.0f} W")
