"""Generate the retrospective GP comparison without modifying original results."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from gp_forecasting import probabilistic_metrics

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/gp'
LABELS={'persistence':'Persistence','seasonal_K3_000':'Fourier only',
        'arima_K0_303':'Nonseasonal ARIMA','combined_K3_101':'Fourier + ARMA',
        'gp_rbf':'RBF GP','gp_periodic':'Periodic GP',
        'gp_composite_a':'Composite GP','gp_composite_b':'Composite GP','gp_composite_c':'Composite GP'}


def main():
    selected=pd.read_csv(OUT/'selected_models.csv')
    name=selected.loc[selected.family.eq('composite'),'model'].iloc[0]
    original=pd.read_csv(ROOT/'reports/test/test_metrics.csv')
    frames=[]
    for model in original.model.unique():
        frame=pd.read_csv(ROOT/f'reports/test/{model}.csv')
        frames.extend({'model':model,'label':LABELS[model],
                       'study':'original frozen comparison',**m} for m in probabilistic_metrics(frame))
    gp=pd.read_csv(OUT/'test_metrics.csv')
    frames.extend({**r,'label':LABELS[r['model']], 'study':'retrospective GP extension'}
                  for r in gp.to_dict(orient='records'))
    comparison=pd.DataFrame(frames)
    comparison.to_csv(OUT/'comparison_metrics.csv',index=False)
    seasons={12:'DJF',1:'DJF',2:'DJF',3:'MAM',4:'MAM',5:'MAM',6:'JJA',7:'JJA',8:'JJA',9:'SON',10:'SON',11:'SON'}
    seasonal=[]
    for row in selected.itertuples():
        f=pd.read_csv(OUT/f'{row.model}_test.csv',parse_dates=['origin','target'])
        f['season']=f.target.dt.month.map(seasons)
        for season,group in f.groupby('season'):
            seasonal.extend({'model':row.model,'family':row.family,'season':season,**m}
                            for m in probabilistic_metrics(group))
    pd.DataFrame(seasonal).to_csv(OUT/'seasonal_metrics.csv',index=False)
    display=comparison[comparison.model.isin(['combined_K3_101','gp_rbf','gp_periodic',name])]
    labels=['Fourier + ARMA','RBF GP','Periodic GP','Composite GP']
    fig,ax=plt.subplots(figsize=(8.5,3.9),layout='constrained')
    for h,offset,color in [(1,-.18,'#A60F2D'),(7,.18,'#4D4D4D')]:
        values=display[display.horizon.eq(h)].set_index('label').loc[labels,'rmse'].to_numpy()
        bars=ax.bar(np.arange(4)+offset,values,.35,label=f'{h} day'+('s' if h>1 else ''),color=color)
        ax.bar_label(bars,fmt='%.3f',padding=3,fontsize=9)
    ax.set(xticks=np.arange(4),xticklabels=labels,ylabel='RMSE (°C)',ylim=(0,9.5),
           title='2024 retrospective GP comparison')
    ax.legend(frameon=False);ax.spines[['top','right']].set_visible(False)
    fig.savefig(OUT/'gp_accuracy.png',dpi=180);plt.close(fig)
    f=pd.read_csv(OUT/f'{name}_test.csv',parse_dates=['origin','target'])
    fig,axes=plt.subplots(2,1,figsize=(10,5.8),layout='constrained',sharex=True)
    for ax,h in zip(axes,[1,7]):
        g=f[f.horizon.eq(h)]
        ax.fill_between(g.target,g.lower,g.upper,color='#A60F2D',alpha=.17,label='95% observation interval')
        ax.plot(g.target,g.actual,color='#252525',lw=.8,label='Observed')
        ax.plot(g.target,g.prediction,color='#A60F2D',lw=.9,label='Composite GP')
        ax.set(title=f'{h}-day horizon',ylabel='Temperature (°C)')
    axes[0].legend(ncol=3,fontsize=8,frameon=False)
    axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    fig.savefig(OUT/'gp_intervals.png',dpi=180);plt.close(fig)
    meta=json.loads((OUT/f'{name}_refit.json').read_text())
    params=np.exp(meta['theta'])
    new=gp[gp.family.eq('composite')].set_index('horizon')
    old=original[original.family.eq('combined')].set_index('horizon')
    winter=pd.DataFrame(seasonal).query('family == "composite" and season == "DJF" and horizon == 7').iloc[0]
    report=['# Gaussian-process extension: retrospective temperature forecasting',
      'This extension was designed after the original 2024 results were examined. '
      '2023 determines GP selection, but the additional 2024 comparison is retrospective. '
      'It is not a new untouched test.',
      '## Connection to the supplied GP lecture',
      'The implementation uses a GP prior, a positive-semidefinite kernel matrix, Gaussian '
      'conditioning, and log-marginal-likelihood optimization, as discussed in lecture slides '
      '13-29. It uses Cholesky solves rather than explicit matrix inversion. The latent posterior '
      'variance is K** - K*X (KXX + noise I)^(-1) KX*. Future-observation intervals add noise variance.',
      '## Models and kernel',
      'The lecture RBF baseline is amplitude × RBF + WhiteKernel. A periodic GP provides '
      'a seasonal-only comparison. The composite GP uses amplitude × periodic + amplitude × '
      'Matérn(ν=1.5) + WhiteKernel. The annual period is fixed at 365.25 days. '
      'The white-noise term belongs to the observation covariance, rather than a smooth latent component.',
      'Each fit centers and scales responses using its fitting observations only. '
      'Five initial candidate fits comprise one RBF, one periodic, and three composite initializations. '
      'Within each family, selection minimizes the equally weighted mean validation RMSE at 1 and 7 days. '
      'All five initial fits and three selected refits converged.',
      f'Selected composite initialization: `{name}`. After refitting through 2023, '
      f'the periodic length scale is {params[1]:.4f} (phase units), the Matérn length scale '
      f'is {params[3]:.4f} days, and the observation-noise variance is {params[4]:.6f} '
      f'in normalized response units. The full fitted parameters are in `{name}_refit.json`.',
      '## Chronological evaluation',
      'Fit 2019-2022, validate 2023, refit through 2023, then fix all kernel parameters, '
      'response mean, and response scale during evaluation. At each daily origin, issue both '
      'forecasts before incorporating the next temperature. Missing observations are omitted '
      'with their absolute calendar coordinates preserved. Targets match the original models: '
      '366 one-day and 360 seven-day predictions.',
      'The exact rolling implementation factors the date-only covariance once. Leading '
      'Cholesky blocks equal the factors available at each historical origin. Forecasts use '
      'only previously revealed innovations. Future target values never enter earlier forecasts.',
      '## Results',
      '| Model | Horizon | RMSE °C | MAE °C | Coverage | Width °C | Gaussian NLPD |',
      '|---|---:|---:|---:|---:|---:|---:|']
    for row in display.itertuples():
        report.append(f'| {row.label} | {row.horizon} | {row.rmse:.3f} | {row.mae:.3f} | {100*row.coverage:.1f}% | {row.mean_width:.3f} | {row.nlpd:.3f} |')
    report.extend([
      f'The composite GP has one-day RMSE {new.loc[1,"rmse"]:.3f}°C versus '
      f'{old.loc[1,"rmse"]:.3f}°C for Fourier-ARMA. At seven days the corresponding values '
      f'are {new.loc[7,"rmse"]:.3f}°C and {old.loc[7,"rmse"]:.3f}°C, a difference of '
      f'{old.loc[7,"rmse"]-new.loc[7,"rmse"]:.4f}°C. This does not establish a meaningful '
      'or statistically significant advantage. The RBF-only GP has poor week-ahead accuracy, '
      'supporting explicit seasonal structure within this comparison.',
      f'Composite-GP seven-day winter coverage is {100*winter.coverage:.1f}% and winter '
      f'RMSE is {winter.rmse:.3f}°C. This standard GP still assumes constant observation noise '
      'and Gaussian distributions; adding kernels does not automatically solve winter calibration.',
      '![Retrospective GP accuracy](gp_accuracy.png)',
      '![Composite GP forecasts and intervals](gp_intervals.png)',
      '## Reproduction',
      'From the project root: `python scripts/run_gp_experiment.py`, '
      '`python scripts/summarize_gp.py`, and '
      '`python -m unittest discover -s scripts -p test_gp_forecasting.py`. '
      'The saved protocol checks code/data hashes before reusing fits. '
      'The original 83-candidate experiment and its frozen results remain separate.',
      'Open `notebooks/temperature_forecasting_demo.ipynb` for the kernel definitions, '
      'validation, result comparison, and independently reconstructed forecast.',
      '## References',
      '- Nghia Hoang. Gaussian Processes: Theory & Applications. Supplied CPTS 570 lecture, slides 13-29 and 36. The lecture PDF is not redistributed.',
      '- scikit-learn Gaussian-process regression documentation: https://scikit-learn.org/stable/modules/gaussian_process.html',
      '- Kernel construction and GP forecasting example: https://scikit-learn.org/stable/auto_examples/gaussian_process/plot_gpr_co2.html',
      'The composite kernel represents annual recurrence and local dependence within one Gaussian process.'
    ])
    (OUT/'results.md').write_text('\n\n'.join(report)+'\n',encoding='utf-8')
    summary={'selected_model':name,'kernel_parameters':meta,'metrics':json.loads(display.to_json(orient='records')),
             'winter_seven_day':winter.to_dict(),'study_status':'retrospective extension'}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    hashes={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(OUT.glob('*.csv'))}
    (OUT/'reproduction_hashes.json').write_text(json.dumps(hashes,indent=2))
    print(display[['label','horizon','rmse','mae','coverage','mean_width']].to_string(index=False))
    print('Saved GP comparison tables, report, figures, and hashes.')


if __name__=='__main__':
    main()
