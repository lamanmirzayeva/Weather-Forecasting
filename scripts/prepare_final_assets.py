"""Build publication tables from frozen predictions, without fitting any models."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/final'
OUT.mkdir(exist_ok=True)
TABLE=ROOT/'paper/tables'
TABLE.mkdir(exist_ok=True)
FIG=ROOT/'paper/figures'
FIG.mkdir(exist_ok=True)
metrics=pd.read_csv(ROOT/'reports/gp/comparison_metrics.csv')
order=['Composite GP','Periodic GP','RBF GP','Fourier + ARMA','Fourier only','Nonseasonal ARIMA','Persistence']
print('Available models:',metrics.label.unique())
# Use the recorded display labels rather than inferring model identities.
assert set(order)==set(metrics.label)
def write_table(name,header,rows,cols):
    tex='\\begin{tabular}{'+cols+'}\n\\toprule\n'+header+r'\\'+'\n\\midrule\n'
    tex+='\n'.join(' & '.join(map(str,row))+r'\\' for row in rows)
    (TABLE/name).write_text(tex+'\n\\bottomrule\n\\end{tabular}\n',encoding='utf-8')
rows=[]
for label in order:
    g=metrics[metrics.label.eq(label)].set_index('horizon')
    rows.append([label,*[f'{g.loc[h,c]:.3f}' for h in [1,7] for c in ['rmse','mae']]])
write_table('point.tex','Model & RMSE (1 d) & MAE (1 d) & RMSE (7 d) & MAE (7 d)',rows,'lrrrr')
rows=[]
for label in order[:4]:
    for r in metrics[metrics.label.eq(label)].itertuples():
        rows.append([label,r.horizon,f'{100*r.coverage:.1f}\\%',f'{r.mean_width:.3f}',f'{r.nlpd:.3f}'])
write_table('uncertainty.tex','Model & Horizon & Coverage & Width ($^\\circ$C) & NLPD',rows,'lrrrr')
val=pd.read_csv(ROOT/'reports/gp/validation_metrics.csv')
rows=[]
for model,g in val.groupby('model',sort=False):
    g=g.set_index('horizon')
    a,b=[g.loc[h,'rmse'] for h in [1,7]]
    rows.append([model.replace('_',r'\_'),f'{a:.4f}',f'{b:.4f}',f'{(a+b)/2:.4f}'])
write_table('validation.tex','Candidate & RMSE (1 d) & RMSE (7 d) & Mean RMSE',rows,'lrrr')
season=pd.read_csv(ROOT/'reports/gp/seasonal_metrics.csv')
season=season[season.family.eq('composite') & season.horizon.eq(7)].set_index('season').loc[['DJF','MAM','JJA','SON']].reset_index()
write_table('seasonal.tex','Season & Targets & RMSE ($^\\circ$C) & Coverage & Width ($^\\circ$C)',[[r.season,r.n,f'{r.rmse:.3f}',f'{100*r.coverage:.1f}\\%',f'{r.mean_width:.3f}'] for r in season.itertuples()],'lrrrr')
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(7.4,2.7))
x=np.arange(len(order));w=.38
for h,offset,color in [(1,-w/2,'#981e32'),(7,w/2,'#7b9bad')]:
    values=[metrics[metrics.label.eq(l)&metrics.horizon.eq(h)].rmse.iloc[0] for l in order]
    ax.bar(x+offset,values,w,label=f'{h}-day',color=color)
ax.set_xticks(x,[l.replace(' + ',' +\n').replace(' ','\n',1) for l in order]);ax.set_ylabel('RMSE (°C)');ax.legend(ncol=2,frameon=False)
fig.tight_layout();fig.savefig(FIG/'gp_accuracy.pdf');fig.savefig(OUT/'accuracy.png',dpi=180);plt.close(fig)
pred=pd.read_csv(ROOT/'reports/gp/gp_composite_a_test.csv',parse_dates=['target'])
fig,axs=plt.subplots(2,1,figsize=(7.4,3.7),sharex=True)
for h,ax in zip([1,7],axs):
    g=pred[pred.horizon.eq(h)]
    ax.fill_between(g.target,g.lower,g.upper,color='#b9d4e3',label='95% interval')
    ax.plot(g.target,g.actual,color='#292929',lw=.65,label='Observed')
    ax.plot(g.target,g.prediction,color='#1f77b4',lw=.8,label='GP mean')
    ax.set_ylabel('°C');ax.set_title(f'{h}-day horizon',fontsize=10)
axs[0].legend(ncol=3,fontsize=8,loc='upper center',frameon=False);fig.tight_layout();fig.savefig(FIG/'gp_intervals.pdf');fig.savefig(OUT/'intervals.png',dpi=180);plt.close(fig)
data=pd.read_csv(ROOT/'data/processed/72785794129_daily.csv',parse_dates=['date'])
fig,ax=plt.subplots(figsize=(7.4,2.1));ax.plot(data.date,data.temperature_c,lw=.55,color='#981e32');ax.set_ylabel('Daily mean (°C)');ax.set_xlabel('Calendar date');fig.tight_layout();fig.savefig(FIG/'gp_data.pdf');plt.close(fig)
payload={'title':'Daily Temperature Forecasting with Composite Gaussian Processes','authors':['Laman Mirzayeva','Jiayu Tian'],'model_order':order,'metrics':json.loads(metrics.to_json(orient='records')),'validation':json.loads(val.to_json(orient='records')),'seasonal_7day':json.loads(season.to_json(orient='records'))}
(OUT/'summary.json').write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8')
print('Created frozen-result publication tables and figures.')
