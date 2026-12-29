import numpy as np
from scipy.optimize import brentq
R=8.314462; T=293.15; P0=85.7e3; g=9.80665; PSI=6894.757
V=0.406*0.305*0.203; P1=P0+30*PSI; Tstd=288.71; Pstd=101325.
GAS={'argon':dict(M=0.039948,mu=2.23e-5,gam=1.667),'air':dict(M=0.028964,mu=1.81e-5,gam=1.4)}
print('--- 1 basics; V L %.2f  P1 abs kPa %.1f'%(V*1e3,P1/1e3))
for lab,Qa in [('2 L/min room',2.0),('2 std L/min (0C,1atm)',2*101.325/85.7*293.15/273.15),('2 std L/min (21C,1atm)',2*101.325/85.7*293.15/294.26)]:
    r=P0*(Qa/60e3)/V/100
    print('%-24s actual %.2f L/min  isothermal %.2f mbar/s  adiabatic Ar %.2f  t60 %.0f s'%(lab,Qa,r,r*1.667,60/r))
print('0.7 m water: %.1f mbar (1000,9.807)  %.1f (998.2, 9.797 Provo)'%(1000*g*0.7/100,998.2*9.797*0.7/100))
AREA={'collar':0.343*0.241,'door':0.406*0.305}
for k,A in AREA.items(): print(k,'m2 %.4f'%A,' '.join('%d mbar: %.0f N'%(p,A*p*100) for p in [60,69,345,1000,2068]))
E=193e9; nu=0.29; Sy=205e6; Su=515e6; a,b=0.406,0.305
def navier(q,t,N=151):
    D=E*t**3/(12*(1-nu**2)); w=Mx=My=0.
    for m in range(1,N,2):
        for n in range(1,N,2):
            c=16*q/(np.pi**6*m*n*D*((m/a)**2+(n/b)**2)**2); s=np.sin(m*np.pi/2)*np.sin(n*np.pi/2)
            w+=c*s; Mx+=c*s*D*np.pi**2*((m/a)**2+nu*(n/b)**2); My+=c*s*D*np.pi**2*((n/b)**2+nu*(m/a)**2)
    return w,6*max(Mx,My)/t**2
print('--- plates (largest wall 406x305), linear')
for t in [1.9e-3,1.5e-3]:
    w,s=navier(6000,t); al=w*E*t**3/(6000*b**4); be=s*t**2/(6000*b**2)
    wc=0.0213*6000*b**4/(E*t**3); sc=0.418*6000*(b/t)**2
    print('t %.1f mm SS(Navier): w %.2f mm (alpha %.4f) sigma %.0f MPa (beta %.3f) w/t %.2f | clamped(Roark coef, memory): w %.2f mm sigma_edge %.0f MPa w/t %.2f'%(t*1e3,w*1e3,al,s/1e6,be,w/t,wc*1e3,sc/1e6,wc/t))
    ah=b/2; km=E*t/(0.802**3*ah**4)
    for edge,wl,sl in [('SS',w,s),('clamped',wc,sc)]:
        kb=6000/wl
        def sol(q):
            ww=brentq(lambda x:kb*x+km*x**3-q,0,1); qb=kb*ww; qm=q-qb
            return ww,sl*qb/6000,0.396*(qm**2*E*ah**2/t**2)**(1/3)
        out=[]
        for p in [60,150,345,1000,2068]:
            ww,sb,sm=sol(p*100); out.append('%d mbar: w %.1f mm, bend %.0f + memb %.0f = %.0f MPa'%(p,ww*1e3,sb/1e6,sm/1e6,(sb+sm)/1e6))
        py=brentq(lambda q:sum(sol(q)[1:])-Sy,100,5e6)
        print('   large-defl',edge,'; '.join(out),'| first yield ~%.0f mbar; linear yield %.0f mbar'%(py/100,Sy/sl*60))
    print('   membrane-only burst (Su 515): %.1f bar'%((Su/0.396)**1.5*t/(ah*np.sqrt(E))/1e5))
print('--- stored energy (net work on lid = isentropic work minus P0*dV), J')
for gname,gd in GAS.items():
    gam=gd['gam']
    for p in [60,345,1000,2068]:
        p1=P0+p*100; W=p1*V/(gam-1)*(1-(P0/p1)**((gam-1)/gam)); net=W-P0*V*((p1/P0)**(1/gam)-1)
        print(gname,p,'mbar: net %.1f J, isentropic total %.0f J, Brode %.0f J; lid 2.3 kg speed if all net -> %.1f m/s'%(net,W,p*100*V/(gam-1),np.sqrt(2*net/2.3)))
def fric(Re): return 64/max(Re,1e-9) if Re<2300 else 0.316*Re**-0.25
def tube_mdot(pb,d,L,gas,K=1.5):
    M=GAS[gas]['M'];mu=GAS[gas]['mu'];Rs=R/M;A=np.pi*d**2/4
    def res(md):
        Re=4*md/(np.pi*d*mu); return md**2*(Rs*T*(fric(Re)*L/d+K+2*np.log(pb/P0)))-A**2*(pb**2-P0**2)
    md=brentq(res,1e-10,5); mach=md*Rs*T/(P0*A)/np.sqrt(GAS[gas]['gam']*Rs*T)
    if mach>1: md=md/mach
    return md
def std(md,gas): return md/(Pstd*GAS[gas]['M']/(R*Tstd))*6e4
def supply(Cv,p2,gas):
    M=GAS[gas]['M'];Gg=M/0.028964;p1b=P1/1e5;p2b=p2/1e5;dp=p1b-p2b
    if dp<=0: return 0.
    q=0.471*6950*Cv*p1b*np.sqrt(1/(Gg*T)) if p2b<=0.5*p1b else 6950*Cv*p1b*(1-2*dp/(3*p1b))*np.sqrt(dp/(p1b*Gg*T))
    return q/6e4*Pstd*M/(R*Tstd)
pb=P0+1000*g*0.7
print('--- 2 tube capacity at %.1f mbar, std L/min (1 atm, 60F); room L/min = std x %.3f'%((pb-P0)/100, Pstd/P0*T/Tstd))
for gas in GAS:
    for L in [1.,2.]:
        print(gas,'L=%g m:'%L,' '.join('%g mm: %.0f'%(d*1e3,std(tube_mdot(pb,d,L,gas),gas)) for d in [4e-3,6e-3,10e-3,12.7e-3]))
    print(gas,'short 4 mm x 30 mm fitting alone: %.0f ; 6 mm x 30 mm: %.0f'%(std(tube_mdot(pb,4e-3,0.03,gas),gas),std(tube_mdot(pb,6e-3,0.03,gas),gas)))
print('--- supply wide open, std L/min, Swagelok choked formula q=0.471*N2*Cv*p1*sqrt(1/(Gg*T)), N2=6950')
for gas in GAS:
    print(gas,' '.join('Cv %g: %.0f (rise %.0f mbar/s)'%(c,std(supply(c,pb,gas),gas),P0*std(supply(c,pb,gas),gas)*Pstd/P0*T/Tstd/6e4/V/100) for c in [0.004,0.01,0.03,0.05,0.1,0.2,0.4]))
    gd=GAS[gas];Rs=R/gd['M'];gam=gd['gam']; CdA=0.1*6.309e-5/np.sqrt(2*PSI/999.)
    md=CdA*P1*np.sqrt(gam/(Rs*T))*(2/(gam+1))**((gam+1)/(2*(gam-1)))
    print('   cross-check ideal choked nozzle, CdA from Cv=0.1 (%.2e m2): %.0f std L/min'%(CdA,std(md,gas)))
print('--- settle pressure, mbar gauge (dry tube, no lid leak)')
for gas in GAS:
    for L in [1.,2.]:
        for d in [4e-3,6e-3,10e-3,12.7e-3]:
            row=[]
            for c in [0.05,0.1,0.2,0.4]:
                ps=brentq(lambda p:supply(c,p,gas)-tube_mdot(p,d,L,gas),P0+1,P1-1)
                row.append('Cv %g: %.0f%s'%(c,(ps-P0)/100,'' if ps<pb else '*'))
            print(gas,'L %g m, bore %g mm:'%(L,d*1e3),'  '.join(row))
print('--- orifice for argon at 30 psig (choked)')
gd=GAS['argon'];Rs=R/gd['M'];gam=gd['gam']
flux=P1*np.sqrt(gam/(Rs*T))*(2/(gam+1))**((gam+1)/(2*(gam-1)))
for Cd in [0.6,0.8,0.95]:
    md5=5/6e4*Pstd*gd['M']/(R*Tstd); print('Cd %.2f: d for 5 std L/min = %.2f mm;'%(Cd,np.sqrt(4*md5/(Cd*flux)/np.pi)*1e3),' '.join('%.1f mm -> %.1f'%(dd,std(Cd*flux*np.pi*(dd*1e-3)**2/4,'argon')) for dd in [0.3,0.4,0.5,0.6,0.8]))
print('--- misc')
for d in [4,6,10,12.7]: print('water in 0.7 m of %g mm bore: %.0f mL'%(d,np.pi*(d*1e-3)**2/4*0.7*1e6))
rho=(P0+3000)*0.039948/(R*T); v=2e-3/60/(np.pi*0.004**2/4); Re=rho*v*0.004/2.23e-5
print('gauge error 2 L/min through 4 mm x 50 mm bulkhead: v %.2f m/s Re %.0f dp %.1f Pa'%(v,Re,0.5*rho*v**2*(64/Re*0.05/0.004+1.5)))
print('gas to raise box 60 mbar: %.2f L ; leak 0.1 L/min -> %.1f mbar/min ; 1 K -> %.1f mbar'%(V*1e3*6000/P0,P0*0.1/(V*1e3)/100,P0/T/100))
