"""Build an independently executable notebook for the GP main method with statistical baselines."""
from pathlib import Path
import nbformat as nbf

ROOT=Path(__file__).resolve().parents[1]
nb=nbf.v4.new_notebook()
md=nbf.v4.new_markdown_cell
code=nbf.v4.new_code_cell
nb.cells=[
md('''# Daily Temperature Forecasting with Composite Gaussian Processes
Laman Mirzayeva and Jiayu Tian · CPTS 570

This notebook applies the mean/kernel/posterior formulation from the supplied GP
lecture. The composite observation covariance adds a periodic kernel (annual
seasonality), a Matérn kernel (short-term variation), and independent white noise.

**Study status:** retrospective comparison after the original 2024 outcomes were
examined. Kernel selection uses 2023, but 2024 is not a new untouched test.
Fourier–ARMA, Fourier-only regression, ARIMA, and persistence remain statistical baselines.

Install `requirements.txt`, then run `python scripts/run_gp_experiment.py` and
`python scripts/summarize_gp.py` before opening this notebook.'''),
code('''from pathlib import Path
import sys, json
import numpy as np
import pandas as pd
from IPython.display import display, Image
from threadpoolctl import threadpool_limits
ROOT = Path.cwd().resolve()
if not (ROOT/'scripts/gp_forecasting.py').exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT/'scripts'))
from gp_forecasting import make_kernel, predict_at_origin
OUT = ROOT/'reports/gp'
protocol = json.loads((OUT/'protocol.json').read_text())
print(protocol['study_status'])
display(pd.read_csv(OUT/'selected_models.csv'))'''),
md(r'''## 1. GP prior and kernel
\[
f(t)\sim\mathcal{GP}(m,k_{\rm periodic}+k_{\rm Matern}),
\qquad y(t)=f(t)+\epsilon_t,\quad\epsilon_t\sim N(0,\sigma_n^2).
\]
The periodic term repeats every 365.25 days. Matérn length scale controls how
quickly local departures decorrelate. The amplitudes control component variances.
WhiteKernel adds independent observation noise. Fit-only centering/scaling is
frozen during evaluation. Kernel hyperparameters maximize log marginal likelihood.'''),
code('''selected = pd.read_csv(OUT/'selected_models.csv')
name = selected.loc[selected.family.eq('composite'), 'model'].iloc[0]
meta = json.loads((OUT/f'{name}_refit.json').read_text())
kernel = make_kernel('composite').clone_with_theta(np.array(meta['theta']))
print(kernel)
print('Exact annual period: 365.25 days')
display(pd.DataFrame({'parameter': kernel.hyperparameters,
                      'value_description': [str(p) for p in kernel.hyperparameters]}))
print('Optimizer:', meta['optimizer'])'''),
md('''## 2. Validation and retrospective comparison
Five initial fits comprise an RBF GP, periodic GP, and three composite
initializations. Select by mean one-day/seven-day validation RMSE. Refit selected
models through 2023, freeze hyperparameters, and condition on new observations
only after issuing forecasts. All models use identical target dates.'''),
code('''display(pd.read_csv(OUT/'validation_metrics.csv')[['model','horizon','rmse','mae']].round(4))
scores = pd.read_csv(OUT/'comparison_metrics.csv')
display(scores[['label','horizon','rmse','mae','coverage','mean_width','nlpd']].round(4))
display(Image(filename=str(OUT/'gp_accuracy.png')))'''),
md('''## 3. Reconstruct a forecast without any future observations
Change ORIGIN within the test year through December 24. This fits no new
hyperparameters. It conditions scikit-learn directly on data available through
the origin and checks the optimized rolling implementation independently.'''),
code('''ORIGIN = pd.Timestamp('2024-07-01')
assert pd.Timestamp('2023-12-31') <= ORIGIN <= pd.Timestamp('2024-12-24')
y = pd.read_csv(ROOT/'data/processed/72785794129_daily.csv',parse_dates=['date']).set_index('date').temperature_c.asfreq('D')
with threadpool_limits(limits=2):
    forecast = predict_at_origin(y, kernel, meta['mean_c'], meta['scale_c'], ORIGIN)
saved = pd.read_csv(OUT/f'{name}_test.csv',parse_dates=['origin','target'])
reference = saved[saved.origin.eq(ORIGIN)]
np.testing.assert_allclose(forecast.prediction, reference.prediction, atol=1e-8)
np.testing.assert_allclose(forecast['std'], reference['std'], atol=1e-8)
forecast['observed_after_forecast'] = y.reindex(forecast.target).to_numpy()
display(forecast.round(4))
print('Independent mean and observation uncertainty match saved forecasts.')'''),
md('''## 4. Uncertainty and limitations
NLPD evaluates Gaussian predictive density and is reported in the original
Celsius scale. Intervals include observation noise but omit kernel-parameter
uncertainty. This GP remains Gaussian with constant white-noise variance, so it
does not automatically solve winter undercoverage. Small RMSE differences do not
establish superiority or significance. Future evaluation should use new stations or genuinely future data.'''),
code('''display(Image(filename=str(OUT/'gp_intervals.png')))
seasonal = pd.read_csv(OUT/'seasonal_metrics.csv')
display(seasonal[seasonal.family.eq('composite')][['season','horizon','rmse','coverage','mean_width']].round(4))'''),
]
nb.metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},
             'language_info':{'name':'python'}}
path=ROOT/'notebooks/temperature_forecasting_demo.ipynb'
nbf.write(nb,path)
print(path)
