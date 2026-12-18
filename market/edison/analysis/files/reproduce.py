from pathlib import Path
import pandas as pd
vpath=Path("part_volumes.csv"); spath=Path("sources.csv")
df=pd.read_csv(vpath); src=pd.read_csv(spath)
t=df[df.customer_type.eq("all (total)")].copy()

import numpy as np
from math import sqrt
missing_keys=sorted(set(k for line in t.sources for k in line.split(';'))-set(src.key)); print('Unmatched total-row source keys:',missing_keys)
print(df[['part_id','customer_type','counts_in_total','units_low','units_mid','units_high']].to_string(index=False))
a=t.set_index('part_id'); levels=['low','mid','high']; ucols=['units_'+k for k in levels]
assert len(a)==6 and a.index.is_unique and not a[ucols].isna().any().any()
segment=df[~df.customer_type.eq('all (total)') & df.counts_in_total.eq(1)].groupby('part_id')[ucols].sum(min_count=1).reindex(a.index)
time=np.sqrt(a.qual_time_months_low*a.qual_time_months_high)
cost=np.sqrt(a.qual_cost_usd_low*a.qual_cost_usd_high)
b=a.benefit_usd_per_yr_mid
score=lambda t,b,c: .40*t*b/12+.20*c
recalc=pd.DataFrame({**{f'annual_spend_usd_{k}':a['units_'+k]*a['price_am_usd_'+k] for k in levels},'am_savings_vs_conv_usd_per_yr_mid':a.units_mid*(a.price_conv_usd_mid-a.price_am_usd_mid),'value_per_month_earlier_usd_mid':b/12,'faster_qual_value_usd_mid':score(time,b,cost)})
print((recalc-a[recalc.columns]).to_string(float_format=lambda n:f'{n:,.5f}')); print((segment-a[ucols]).to_string()); print(pd.DataFrame({'geomean_time':time,'geomean_cost':cost,'qualification':recalc.faster_qual_value_usd_mid}).to_string())

rng=np.random.default_rng(2026)
N=10_000
tri=lambda lo,md,hi: rng.triangular(lo,md,hi,size=(N,len(a)))
vol=tri(*(a[f'units_{k}'].to_numpy() for k in levels))
price=tri(*(a[f'price_am_usd_{k}'].to_numpy() for k in levels))
ben=tri(.5*b.to_numpy(),b.to_numpy(),2*b.to_numpy())
spend=vol*price
qsim=score(time.to_numpy(),ben,cost.to_numpy())
assert (np.sort(qsim,axis=1)[:,-1]>np.sort(qsim,axis=1)[:,-2]).all()
first_counts=np.bincount(qsim.argmax(axis=1),minlength=len(a))
sim=pd.DataFrame(np.column_stack([np.percentile(spend,[10,50,90],axis=0).T,np.percentile(qsim,[10,50,90],axis=0).T,first_counts,first_counts/N]),index=a.index,columns=[f'{label}_usd_p{p}' for label in ['annual_spend','faster_qual_value'] for p in [10,50,90]]+['n_rank_first','prob_rank_first'])
sim['n_rank_first']=sim.n_rank_first.astype(int)
print(sim.to_string(float_format=lambda x:f'{x:,.4f}'))
base=recalc.faster_qual_value_usd_mid
lohi={'Qualification time':(score(a.qual_time_months_low,b,cost),score(a.qual_time_months_high,b,cost)), 'Annual benefit':(score(time,.5*b,cost),score(time,2*b,cost)), 'Qualification cost':(score(time,b,a.qual_cost_usd_low),score(time,b,a.qual_cost_usd_high)), 'Units':(base,base), 'Printed price':(base,base)}
base_rank=base.rank(ascending=False,method='min').astype(int)
records=[]
for driver,(lo,hi) in lohi.items():
 for part in a.index:
  for endpoint, val in [('low',lo[part]),('high',hi[part])]:
   scenario=base.copy(); scenario[part]=val
   rank=scenario.rank(ascending=False,method='min').astype(int)
   others=base.drop(part)
   flips=int(((others<base[part])!=(others<val)).sum())
   winner,runner=scenario.nlargest(2).index
   records.append((part,driver,endpoint,base[part],val,base_rank[part],rank[part],flips,winner,runner,scenario[winner]-scenario[runner]))
oat=pd.DataFrame(records,columns=['part_id','input','endpoint','baseline_value_usd','scenario_value_usd','baseline_rank','scenario_rank','pairwise_reversals','winner','runner_up','winner_margin_usd'])
span=pd.DataFrame({key:hi-lo for key,(lo,hi) in lohi.items()})
print(span.to_string(float_format=lambda x:f'{x:,.0f}')); print(oat.groupby('input').pairwise_reversals.agg(['sum','max'])); print(oat[oat.winner!=base.idxmax()].to_string(index=False)); print(oat.sort_values('pairwise_reversals',ascending=False).head(10).to_string(index=False))

method_rows=[]
def m(part,text,field,expression,implied,status='Match',note=''):
 part_id=a.index[int(part[1:])-1]
 raw=a.loc[part_id,text]; stored=a.loc[part_id,field]
 method_rows.append((part_id,text,field,expression,implied,stored,implied-stored,status,note,raw))
for part,low,mid,high in [('P1',500,900,1300),('P2',75*1,150*1.5,240*2.5),('P5',1300,1000*5,2000*10)]:
 for level,result in zip(levels,[low,mid,high]):
  m(part,'method',f'units_{level}','Direct low/mid/high estimate; see original text',result)
for level,val,ex in [('low',955*.10*1,'955 × 10% × 1'),('high',955*.25*2.5,'955 × 25% × 2.5')]:
 m('P2','method',f'units_{level}',ex,val, 'Bridge not explained' if level=='low' else 'Rounding', 'Literal endpoint calculation from the opening rule, rather than the stated intermediate powered-satellite count.')
for part,exprs,vals in [('P3',['1407 × 18.5 × 1.05','2100 × 18.5 × 1.08','2600 × 19 × 1.17'],[1407*18.5*1.05,2100*18.5*1.08,2600*19*1.17]),('P4',['57 + 51 × 4 + 30','60 × 2 + 90 × 4 + 50','144 × 4 + 120 × 4 + 300'],[57+51*4+30,60*2+90*4+50,144*4+120*4+300]),('P6',['10 × 70 + 940 × 0.5','15 × 100 + 940 × 1','20 × 150 + 940 × 2'],[10*70+940*.5,15*100+940,20*150+940*2])]:
 for level,expr,val in zip(levels,exprs,vals):
  stored=a.loc[a.index[int(part[1:])-1],f'units_{level}']
  m(part,'method',f'units_{level}',expr,val,'Rounding' if stored!=val else 'Match',{'P3':'Text prints 27,300 / 42,000 / 57,800 before any coarser rounding.','P4':'The text outputs are 291 / 530 / 1,356.','P6':'The text outputs are 1,170 / 2,440 / 4,880.'}[part])
weights=[210,260,300,25,15,3,85]; wprices=[10_000,30_000,30_000,300_000,500_000,3_000_000,50_000]
m('P1','method','price_am_usd_mid','Weighted price, $47.15M / 898',np.dot(weights,wprices)/sum(weights),'Rounding','Text says about $50K.')
m('P4','method','price_am_usd_mid','(120 × 800 + 360 × 2500 + 50 × 800) / 530',(120*800+360*2500+50*800)/530,'Rounding','Text prints $1,950.')
for part,scalar in [('P1',2),('P3',1/.7),('P5',2)]:
 for level in levels:
  r=a.loc[a.index[int(part[1:])-1]]
  conv=r[f'price_am_usd_{level}']*scalar
  m(part,'method',f'price_conv_usd_{level}','Printed price / 0.7' if part=='P3' else '2 × printed price',conv,'Rounding' if part=='P3' else ('Mismatch' if conv!=r[f'price_conv_usd_{level}'] else 'Match'))
for part,n,p,c in [('P1',900,50_000,100_000),('P2',225,40_000,200_000),('P3',42_000,2_000,2_900),('P4',530,1_900,1_800),('P5',5_000,1_500,3_000),('P6',2_400,4_000,6_000)]:
 note='Literal $1.9K shorthand is not the $1,950 used to obtain the stated result.' if part=='P4' else ''
 m(part,'method','annual_spend_usd_mid',f'{n} × {p}',n*p,'Mismatch' if part=='P4' else 'Match',note)
 m(part,'method','am_savings_vs_conv_usd_per_yr_mid',f'{n} × ({c} − {p})',n*(c-p),'Mismatch' if part=='P4' else 'Match',note or ('Uses the typed 2,400 units; the preceding mid-volume build gives 2,440.' if part=='P6' else ''))
for part,expression,val,stat,note in [
 ('P1','0.15 × 45,000,000',.15*45e6,'Match',''),
 ('P2','0.10 × 225 × (200000 − 40000) + 6900 × 225',.10*225*160000+6900*225,'Match','Matches with the stated intermediate $6.9K per tank.'),
 ('P2','0.10 × 225 × (200000 − 40000) + (0.15 × 7.12 × 6500) × 225',.10*225*160000+(.15*7.12*6500)*225,'Intermediate rounding','Full precision implies $5.16195M; using the stated $6.9K per tank gives the stored $5.15250M.'),
 ('P3','0.25 × 5000 × 6630',.25*5000*6630,'Match',''),
 ('P4','0.20 × 530 × 1950 + (10 × 145) × (0.50 × 0.30 × 13200)',.20*530*1950+(10*145)*(.50*.30*13200),'Precision difference','Both the full calculation and the stored value round to the text’s $3.08M.'),
 ('P5','5000 × 1500 × 1.75 × 0.25',5000*1500*1.75*.25,'Match',''),
 ('P6','0.10 × 2400 × (6000 − 4000) + 0.20 × 480 × 4000',.10*2400*(6000-4000)+.20*480*4000,'Match','Uses 2,400 from the total row, not 2,440 from the volume build.')]:
 m(part,'benefit_method','benefit_usd_per_yr_mid',expression,val,stat,note)
method_table=pd.DataFrame(method_rows,columns=['part_id','text_column','numeric_column','expression','calculated_from_text','stored','calculated_minus_stored','status','interpretation','original_text']).sort_values('part_id',kind='stable')
print(method_table.loc[method_table.status.ne('Match'),method_table.columns[:-1]].to_string(index=False))

import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter
out=Path('market_audit'); out.mkdir(exist_ok=True)
labels=['P1  Injector','P2  Tank','P3  Fuel nozzle','P4  Pylon bracket','P5  Kick bracket','P6  Horn']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':False})
fig, axs=plt.subplots(1,3,figsize=(11,3.5),sharey=True,gridspec_kw={'width_ratios':[1,1,1.04]})
for ax,key,title,xlim,ticks,col in zip(axs[:2],['annual_spend','faster_qual_value'],['a   Annual printed spend','b   Faster qualification value'],[(.6,150),(.1,15)],[[1,3,10,30,100],[.1,.3,1,3,10]],['#0072B2','#007D65']):
    qlo,qmd,qhi=[sim[f'{key}_usd_p{i}'].to_numpy()/1e6 for i in [10,50,90]]
    ax.errorbar(qmd,np.arange(6),xerr=[qmd-qlo,qhi-qmd],fmt='o',markersize=5,lw=1.8,capsize=3,color=col)
    ax.set(xscale='log',xlim=xlim,xlabel='USD millions (log scale)')
    ax.xaxis.set_major_locator(FixedLocator(ticks)); ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_: f'{x:g}'))
    ax.minorticks_off(); ax.set_title(title,loc='left',fontweight='bold',fontsize=10,pad=10)
    ax.grid(axis='x',color='#dddddd',lw=.7)
ax=axs[2]
x=100*sim.prob_rank_first.to_numpy(); y=np.arange(6)
ax.barh(y,x,height=.53,color='#007D65',alpha=.85)
for yi,xi in zip(y,x):
    ax.text(xi+2 if xi<80 else xi-2,yi,f'{xi:.2f}%',va='center',ha='left' if xi<80 else 'right',color='#222222' if xi<80 else 'white',fontsize=8)
ax.set(xlim=(0,100),xticks=[0,25,50,75,100],xlabel='Share of draws (%)')
ax.set_title('c   Ranks first by qualification value',loc='left',fontweight='bold',fontsize=10,pad=10)
ax.grid(axis='x',color='#dddddd',lw=.7); ax.set_axisbelow(True)
axs[0].set_yticks(y,labels); axs[0].set_ylim(5.55,-.55)
for ax in axs: ax.tick_params(axis='y',length=0)
fig.subplots_adjust(left=.14,right=.985,top=.86,bottom=.21,wspace=.29)
fig.text(.14,.045,'Dots show medians; bars show 10th–90th percentiles. 10,000 independent triangular draws per part.',fontsize=8,color='#404040')
fig_path=out/'monte_carlo.png'; fig.savefig(fig_path,dpi=350,facecolor='white'); plt.close(fig)

stored=a[recalc.columns]
formula_audit=pd.concat({'stored':stored.stack(),'recomputed':recalc.stack(),'recomputed_minus_stored':(recalc-stored).stack()},axis=1).rename_axis(['part_id','derived_column']).reset_index()
formula_audit['mismatch_at_stored_precision']=formula_audit.recomputed_minus_stored.abs().gt(.500001)
assert len(formula_audit)==36 and not formula_audit.mismatch_at_stored_precision.any()
segment_audit=pd.concat({'stored':a[ucols].stack(),'counted_segments':segment.stack(),'counted_minus_stored':(segment-a[ucols]).stack()},axis=1).rename_axis(['part_id','units_column']).reset_index()
tables={'formula_audit':formula_audit,'segment_reconciliation':segment_audit,'method_audit':method_table,'monte_carlo':sim.reset_index(),'sensitivity_endpoints':oat,'sensitivity_spans':span.reset_index()}
for name,table in tables.items(): table.to_csv(out/f'{name}.csv',index=False)
