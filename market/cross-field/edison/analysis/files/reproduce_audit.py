import csv
from pathlib import Path
import pandas as pd

p, s = Path('part_volumes.csv'), Path('sources.csv')
with p.open(newline='', encoding='utf-8') as f:
    D = pd.DataFrame(list(csv.DictReader(f)))
levels = ['low', 'mid', 'high']
total = D.customer_type.eq('all (total)')


import numpy as np, re, math
from decimal import Decimal
N=D.copy()
numcols=[k for k in D if k.startswith(('units_','price_','annual_spend','am_savings','value_per','faster_qual_value_usd','benefit_usd','qual_time_','qual_cost_','lead_'))]
N[numcols]=N[numcols].apply(pd.to_numeric,errors='coerce'); T=N.loc[total].set_index('part_id',drop=False); counted=N[N.counts_in_total.eq('1')]; assert T.index.is_unique

def half3(x):
 return 0 if not x else 0.5*10**(math.floor(math.log10(abs(x)))-2)

def err(x,y,tol):
 return abs(x-y)>tol+1e-7

def dollars(s):
 m=re.fullmatch(r'\$?(-?[\d,.]+)([KBM]?)',s)
 return float(m[1].replace(',',''))*{'':1,'K':1e3,'M':1e6,'B':1e9}[m[2]]

def quantum(s):
 raw, mag=re.fullmatch(r'\$?(-?[\d,.]+)([KBM]?)',s).groups()
 return {'':1,'K':1e3,'M':1e6,'B':1e9}[mag]*10**(-len(raw.partition('.')[2]))

qual={}
for i,r in T.iterrows():
 m=re.search(r'40% x ([\d.]+) months.*?20% x (\$[\d.]+[KM])',r.faster_qual_value_method)
 assert m
 qual[i]=dict(t=float(m[1]), c=dollars(m[2]), ht=quantum(m[1])/2, hc=quantum(m[2])/2)

audit=[]
def rec(r,col,x,tol,rule):
 y=r[col]; diff=y-x; status=('not computable' if pd.notna(y) else 'unavailable') if pd.isna(x) else ('missing output' if pd.isna(y) else ('mismatch' if err(x,y,tol) else 'matches'))
 audit.append([r.part_id,r.customer_type,col,y,x,diff,tol,status,rule])
for _,r in N.iterrows():
 for l in levels:
  a,u=r[f'price_am_usd_{l}'],r[f'units_{l}']; col=f'annual_spend_usd_{l}'
  if pd.notna(a*u) or pd.notna(r[col]): rec(r,col,a*u,0.5,'unit count × printed price')
 x=r.units_mid*(r.price_conv_usd_mid-r.price_am_usd_mid); col='am_savings_vs_conv_usd_per_yr_mid'
 if pd.notna(x) or pd.notna(r[col]): rec(r,col,x,0.5,'unit count × (conventional price − printed price)')
 if pd.notna(r.benefit_usd_per_yr_mid):
  b=r.benefit_usd_per_yr_mid/12; rec(r,'value_per_month_earlier_usd_mid',b,0.5,'annual benefit / 12')
  q=qual[r.part_id]; x=.4*q['t']*b+.2*q['c']; tol=.4*q['ht']*abs(b)+.2*q['hc']+0.5
  rec(r,'faster_qual_value_usd_mid',x,tol,'40% time × monthly benefit + 20% cost; tolerate displayed mid-input rounding')
unit=[]
for i,r in T.iterrows():
 g=counted[counted.part_id.eq(i)]
 for l in levels:
  u=f'units_{l}'; x=g[u].sum(min_count=1); unit.append([i,l,r[u],x,x-r[u]])
  for name in ['am','conv']:
   pcol=f'price_{name}_usd_{l}'; gg=g.dropna(subset=[pcol,u]); x=np.average(gg[pcol],weights=gg[u]) if gg[u].sum()>0 else np.nan
   rec(r,pcol,x,half3(x) if np.isfinite(x) else np.nan,'unit-weighted mean across counted rows with a price (3 significant figures)')
A=pd.DataFrame(audit,columns=['part','customer_type','column','typed','recomputed','typed_minus_recomputed','rounding_allowance','status','rule']); U=pd.DataFrame(unit,columns=['part','level','typed','sum_counted','sum_minus_total']);
print(A.groupby(['rule','status']).size()); print(A[~A.status.eq('matches')].to_string(index=False)); print(A[A.column.eq('faster_qual_value_usd_mid')].to_string(index=False)); print(U.pivot(index='part',columns='level',values='sum_minus_total')); print(T[['lead_am_weeks_low','lead_am_weeks_high','lead_conv_weeks_low','lead_conv_weeks_high']]); print(qual)

S=pd.read_csv(s,dtype=str,keep_default_na=False); refs=[]
for _,r in D.iterrows():
 for k in r.sources.split(';'):
  k=k.strip()
  if k: refs.append([r.part_id,r.customer_type,k,k in set(S.key.str.strip())]);
R=pd.DataFrame(refs,columns=['part','customer_type','key','in_sources']); print(R.shape,R.key.nunique(),S.key.nunique(),D.sources.eq('').sum(),S.key.duplicated().sum()); print(R[~R.in_sources].to_string(index=False));
print(D.loc[total,['part_id','sources']].to_string(index=False))

text=[]
def note(i,field,col,expr,x,printed=np.nan,mode='primary'):
 typed=T.loc[i,col]
 # Compare numeric text and table at the nominal reporting precision, accepting exact half-step ties.
 tol=half3(typed)
 text.append([i,field,col,mode,expr,x,printed,typed,typed-x,tol,not err(x,typed,tol),np.nan if pd.isna(printed) else not err(printed,typed,tol),np.nan if pd.isna(printed) else not err(printed,x,half3(x))])

inputs={
 'E1-h2-burner': ([[6300,10800,17600],[6300,10100,15100],[5,20,60]], [(10800,20000),(10100,15000),(20,10000)], [(10800,24000),(10100,18000)], '.10 × (10,100 × 15,000)', .10*(10100*15000), 15.2e6),
 'I1-interbody-cage': (None,None,None, '38 × .50 × 100,000 + .01 × (181,500 × 3,000)', 38*.50*100000+.01*181500*3000,7.34e6),
 'E2-cooled-vane': (None,[(15600,30000),(11830,80000),(6370,50000)],[(15600,30000),(11830,80000),(6370,50000)],'40 × 3 × 6,000 × 40',40*3*6000*40,28.8e6),
 'N2-irradiation-capsule': ([[150,350,600],[40,100,200],[2,5,10]],[(350,1500),(100,30000),(5,25000)],[(350,2500),(100,40000),(5,30000)],'.10 × 20 × 1,200,000',.10*20*1200000,2.4e6),
 'I3-patient-specific': ([[500,1200,3000],[200,600,1500],[100,300,750],[50,150,400]],[(1200,8000),(600,4000),(300,10000),(150,25000)],[(1200,3000),(600,1500),(300,3000)],'1,500 × 2,250',1500*2250,3.38e6),
 'N1-debris-filter': (None,[(3130,10000),(4000,3500),(11900,8700)],[(3130,7000),(4000,3750),(11900,6350)],'24 × .30 × 2,000,000',24*.30*2e6,14.4e6)}
text_prices={'E1-h2-burner':(17600,21100),'I1-interbody-cage':(3000,3000),'E2-cooled-vane':(51300,51300),'N2-irradiation-capsule':(8020,11000),'I3-patient-specific':(8330,2570),'N1-debris-filter':(7820,5910)}
for i,r in T.iterrows():
 method=r.method; bmethod=r.benefit_method; fmethod=r.faster_qual_value_method
 units,ap,cp,be,b,bwritten=inputs[i]
 note(i,'benefit_method','benefit_usd_per_yr_mid',be,b,bwritten)
 if units:
  for l,values in zip(levels,zip(*units)):
   note(i,'method',f'units_{l}',' + '.join(map(str,values)),sum(values))
 elif i=='E2-cooled-vane':
  for l,new,repl,seg,stated in zip(levels,[450,600,800],[450,700,1250],[22,26,32],[19800,33800,65600]):
   note(i,'method',f'units_{l}',f'({new} + {repl}) × {seg}',(new+repl)*seg,stated)
 elif i=='N1-debris-filter':
  note(i,'method','units_mid','3,130 + 4,000 + 11,900',3130+4000+11900,19030)
 else:
  note(i,'method','units_mid','455,500 × 1.15 × .65 × 1.5 × .65',455500*1.15*.65*1.5*.65,330000,'explicit coarse rounding (text gives 332,000 before rounding)')
  note(i,'method','units_low','stated low',250000,250000); note(i,'method','units_high','stated high',450000,450000)
  for l,v in zip(levels,[2000,3000,5000]):
   note(i,'method',f'price_conv_usd_{l}',f'conventional assumed equal to printed ({v:,})',v,v,'assumption, not weighted mean')
 for typ,pairs,stated in zip(['am','conv'],[ap,cp],text_prices[i]):
  if pairs:
   w=sum(v for v,p in pairs); note(i,'method',f'price_{typ}_usd_mid','('+' + '.join(f'{v} × {p}' for v,p in pairs)+f') / {w}',sum(v*p for v,p in pairs)/w,stated)
 # The prose explicitly uses the rounded total prices for spend and savings.
 m=re.search(r'annual spend mid = ([\d,]+) x (\$[\d.]+[KM]?) = (\$[\d.]+[KMB]?)',method); u,a,out=m.groups(); uu=dollars(u); aa=dollars(a)
 note(i,'method','annual_spend_usd_mid',f'{u} × {a}',uu*aa,dollars(out))
 m=re.search(r'AM savings vs conventional mid = ([\d,]+) x \((\$[\d.]+[KM]?) - (\$[\d.]+[KM]?)\) = (-?\$[\d.]+[KMB]?)',method); u,c,a,out=m.groups()
 note(i,'method','am_savings_vs_conv_usd_per_yr_mid',f'{u} × ({c} − {a})',dollars(u)*(dollars(c)-dollars(a)),dollars(out.replace('-$','$-')))
 m=re.search(r'= ([\d.]+) months sooner x (\$[\d.]+[KM]?)\/month .*?= (\$[\d.]+[KM]?)',fmethod); duration,monthly,out=m.groups(); months=float(duration); mo=dollars(monthly); result=dollars(out); q=qual[i]
 note(i,'faster_qual_value_method','value_per_month_earlier_usd_mid',f'{r.benefit_usd_per_yr_mid:,.0f} / 12',r.benefit_usd_per_yr_mid/12,mo)
 note(i,'faster_qual_value_method','faster_qual_value_usd_mid','0.40 × stated mid time × (table benefit / 12) + 0.20 × stated mid cost',.4*q['t']*r.benefit_usd_per_yr_mid/12+.2*q['c'],result)
 note(i,'faster_qual_value_method','faster_qual_value_usd_mid',f'{duration} × {monthly} + 0.20 × {q["c"]:,.0f}',months*mo+.2*q['c'],result,'literal rounded intermediates')
M=pd.DataFrame(text,columns=['part','text_field','column','interpretation','expression','recomputed_from_text','stated_result_in_text','typed','typed_minus_recomputed','rounding_allowance','computed_agrees_with_typed','stated_agrees_with_typed','stated_agrees_with_computed']);
print(M[~M.computed_agrees_with_typed].to_string(index=False)); print('STATED VS TYPED'); print(M[M.stated_agrees_with_typed.eq(False)].to_string(index=False)); print('STATED VS COMPUTED'); print(M[M.stated_agrees_with_computed.eq(False)].to_string(index=False)); print('checks',len(M))

rng=np.random.default_rng(20260812); draws=10_000
sim={}; o=[]; modal={}
for i,r in T.iterrows():
 u=[r[f'units_{l}'] for l in levels]; p_am=[r[f'price_am_usd_{l}'] for l in levels]; b=r.benefit_usd_per_yr_mid; q=qual[i]; t,c=q['t'],q['c'];
 f=lambda annual,ms,cost: .4*ms*annual/12+.2*cost
 sim[i]={'spend':rng.triangular(*u,draws)*rng.triangular(*p_am,draws),'qual':f(rng.triangular(.5*b,b,2*b,draws),t,c)}
 base=f(b,t,c); modal[i]=base
 ranges={'Annual benefit':([.5*b,2*b],lambda x:f(x,t,c)),'Qualification time':([r.qual_time_months_low,r.qual_time_months_high],lambda x:f(b,x,c)),'Qualification cost':([r.qual_cost_usd_low,r.qual_cost_usd_high],lambda x:f(b,t,x)),'Annual units':([u[0],u[-1]],lambda x:base),'Printed price':([p_am[0],p_am[-1]],lambda x:base)}
 for name,((lo,hi),g) in ranges.items():
  vlo,vhi=g(lo),g(hi); o.append([i,name,lo,hi,vlo,base,vhi,vhi-vlo,max(abs(vlo-base),abs(vhi-base))]);
Q=pd.DataFrame({i:v['qual'] for i,v in sim.items()}); first=Q.idxmax(axis=1).value_counts().reindex(T.index,fill_value=0)
P=pd.DataFrame([[i,*np.percentile(v['spend'],[10,50,90]),*np.percentile(v['qual'],[10,50,90]),first[i],first[i]/draws] for i,v in sim.items()],columns=['part','annual_spend_p10','annual_spend_p50','annual_spend_p90','faster_qual_value_p10','faster_qual_value_p50','faster_qual_value_p90','first_draws','p_first']).sort_values('faster_qual_value_p50',ascending=False)
O=pd.DataFrame(o,columns=['part','input','input_low','input_high','value_at_low','value_at_mid','value_at_high','high_minus_low','largest_deviation_from_mid']);
for ix,row in O.iterrows():
 for side in ['low','high']:
  scenario=modal|{row.part:row[f'value_at_{side}']}; O.loc[ix,f'rank_at_{side}']=sorted(scenario,key=scenario.get,reverse=True).index(row.part)+1; O.loc[ix,f'leader_at_{side}']=max(scenario,key=scenario.get)
print(P.to_string(index=False)); print((O.pivot(index='part',columns='input',values='high_minus_low')/1e6).round(4));
print(O.nlargest(8,'largest_deviation_from_mid').to_string(index=False));
E='E2-cooled-vane'; F='N1-debris-filter'; tip=(modal[F]-.2*qual[E]['c'])*12/(.4*qual[E]['t']); print('breakeven E2 benefit',tip,tip/T.loc[E,'benefit_usd_per_yr_mid']-1)

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, NullFormatter
labels=['Cooled vane (E2)','Debris filter (N1)','H₂-ready burner (E1)','Interbody cage (I1)','Patient-specific implant (I3)','Irradiation capsule (N2)']
assert list(P.part.str.extract(r'(^[A-Z]\d)',expand=False))==['E2','N1','E1','I1','I3','N2']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.linewidth':0.7,'pdf.fonttype':42,'svg.fonttype':'none'})
fig,ax=plt.subplots(1,3,figsize=(9.7,3.35),sharey=True,gridspec_kw={'width_ratios':[1,1,.26]}); fig.subplots_adjust(left=.205,right=.98,wspace=.22,bottom=.20,top=.74)
y=np.arange(len(P))
for a,prefix,color,title,ticks in zip(ax[:2],['annual_spend','faster_qual_value'],['#0072B2','#B74B00'],['a   Annual spend','b   Faster qualification value'],[[3,10,30,100,300,1000,3000],[1,2,5,10,20,50,100]]):
 lo,mid,hi=[P[f'{prefix}_p{k}'].to_numpy()/1e6 for k in (10,50,90)]
 a.hlines(y,lo,hi,color=color,linewidth=2.25); a.scatter(mid,y,s=27,color=color,zorder=3,edgecolor='white',linewidth=.45)
 a.set_xscale('log'); a.set_xticks(ticks); a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:,.0f}')); a.xaxis.set_minor_formatter(NullFormatter()); a.tick_params(axis='x',which='minor',length=0)
 a.tick_params(axis='y',length=0); a.set_xlabel('USD millions (log scale)'); a.set_title(title,loc='left',fontsize=10,fontweight='bold',pad=10); a.grid(axis='x',linewidth=.55,color='#e0e0e0'); a.set_axisbelow(True)
 a.set_xlim((2.3,3950) if prefix=='annual_spend' else (.94,103))
ax[0].set_yticks(y,labels); ax[0].set_ylim(5.65,-.65); ax[1].tick_params(labelleft=False); ax[2].set_axis_off()
ax[2].text(.5,1.055,'Ranks first',transform=ax[2].transAxes,ha='center',va='bottom',fontweight='bold',fontsize=9)
for j,prob in enumerate(P.p_first): ax[2].text(.5,j,f'{prob:.2%}',ha='center',va='center',transform=ax[2].get_yaxis_transform(),fontsize=9)
fig.text(.205,.96,'Market spend and faster qualification: simulated ranges',fontsize=12,fontweight='bold',va='top'); fig.text(.205,.885,'Dots show medians; lines show 10th–90th percentiles (10,000 draws).',fontsize=9,va='top')


out = Path('am_market_audit')
out.mkdir(exist_ok=True)
for fname, variable in {'derived_fields': 'A', 'unit_reconciliation': 'U', 'method_text_checks': 'M', 'source_key_checks': 'R', 'monte_carlo': 'P', 'one_at_a_time': 'O'}.items():
    globals()[variable].to_csv(out / f'{fname}.csv', index=False)
fig.savefig(out / 'market_uncertainty.png', dpi=320, facecolor='white')
plt.close(fig)
