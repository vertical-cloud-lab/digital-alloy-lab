import numpy as np
from scipy.stats import norm
def lang(sig,rho,f): return 0.34*(8*np.pi*sig/(rho*f**2))**(1/3)*1e6  # um
def frac(d50,sg,lo,hi):  # mass fraction, lognormal by mass with geometric sd sg
    s=np.log(sg); return norm.cdf((np.log(hi)-np.log(d50))/s)-norm.cdf((np.log(lo)-np.log(d50))/s)
# Al-Si melt ~620-700 C: sigma 0.80-0.90 N/m, rho 2350-2400 (from memory, unverified)
print("Lang d (um), sigma=0.85, rho=2380:")
for f in (20e3,35e3,40e3):
    print(f/1e3,"kHz:",round(lang(.85,2380,f),1),"range",round(lang(.80,2400,f),1),round(lang(.90,2350,f),1))
# scenarios: measured d50 = k * Lang (k 0.5..1.0), geometric sd 1.4..1.8 (from memory)
sc={"low":(1.0,1.8,0.45),"expected":(0.75,1.5,0.30),"high":(0.5,1.35,0.15)}  # k, sg, loss (skull/heel/splat/satellite/oxide)
for f in (20e3,35e3,40e3):
    for n,(k,sg,loss) in sc.items():
        d50=k*lang(.85,2380,f)
        y15=frac(d50,sg,15,63); y20=frac(d50,sg,20,63)
        print(f"{f/1e3:.0f}kHz {n}: d50={d50:.0f} sg={sg} in15-63={y15:.2f} in20-63={y20:.2f} loss={loss}"
              f" -> of charge 20-63={(1-loss)*y20:.3f}")
        if f==35e3:
            g=300*(1-loss)*y20
            print("   g/run 20-63:",round(g,1)," runs per kg:",round(1000/g,1) if g>0 else None)
