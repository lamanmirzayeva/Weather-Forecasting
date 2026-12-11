"""Retrospective GP extension; never overwrite or retune the original results."""
from pathlib import Path
import hashlib
import json
import platform
import sys
import time
import warnings

import numpy as np
import pandas as pd
import scipy
from scipy.optimize import minimize
import sklearn
from threadpoolctl import threadpool_limits
from gp_forecasting import fit_gp, make_kernel, rolling_gp, probabilistic_metrics

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'reports/gp'
SPECS = [
    {'name': 'gp_rbf', 'family': 'rbf', 'short_scale': 7., 'periodic_scale': 1.},
    {'name': 'gp_periodic', 'family': 'periodic', 'short_scale': 7., 'periodic_scale': 1.},
    {'name': 'gp_composite_a', 'family': 'composite', 'short_scale': 2., 'periodic_scale': .5},
    {'name': 'gp_composite_b', 'family': 'composite', 'short_scale': 7., 'periodic_scale': 1.},
    {'name': 'gp_composite_c', 'family': 'composite', 'short_scale': 21., 'periodic_scale': 2.},
]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Optimizer:
    """Bounded L-BFGS-B; a predeclared longer retry if convergence fails."""
    def __init__(self):
        self.runs = []

    def __call__(self, obj_func, initial_theta, bounds):
        theta = initial_theta
        for budget in (120, 300):
            result = minimize(obj_func, theta, method='L-BFGS-B', jac=True,
                              bounds=bounds, options={'maxiter': budget, 'ftol': 1e-9})
            self.runs.append({'success': bool(result.success), 'iterations': int(result.nit),
                              'message': str(result.message), 'budget': budget})
            theta = result.x
            if result.success:
                break
        return theta, float(result.fun)


def estimate(y, kernel, meta_path):
    """Cache actual fits with frozen data/code protocol fingerprint."""
    if meta_path.exists():
        meta = json.loads(meta_path.read_text())
        return kernel.clone_with_theta(np.array(meta['theta'])), meta
    optimizer = Optimizer()
    then = time.perf_counter()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        model, mean, scale = fit_gp(y, kernel, optimizer)
    meta = {'theta': model.kernel_.theta.tolist(), 'kernel': str(model.kernel_),
            'mean_c': mean, 'scale_c': scale,
            'log_marginal_likelihood': float(model.log_marginal_likelihood_value_),
            'optimizer': optimizer.runs, 'converged': optimizer.runs[-1]['success'],
            'warnings': sorted(set(str(w.message) for w in caught)),
            'fit_seconds': time.perf_counter()-then,
            'fit_start': str(y.index.min().date()), 'fit_end': str(y.index.max().date()),
            'observations': int(y.notna().sum())}
    meta_path.write_text(json.dumps(meta, indent=2))
    return model.kernel_, meta


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data_path = ROOT/'data/processed/72785794129_daily.csv'
    y = pd.read_csv(data_path, parse_dates=['date']).set_index('date').temperature_c.asfreq('D')
    protocol = {'study_status': 'retrospective extension: 2024 outcomes already examined in original study',
                'training': '2019-01-01/2022-12-31', 'validation': '2023-01-01/2023-12-31',
                'retrospective_comparison': '2024-01-01/2024-12-31',
                'selection': 'minimum equal-weight mean validation RMSE at horizons 1 and 7, per kernel family',
                'horizons': [1, 7], 'annual_period_days': 365.25, 'matern_nu': 1.5,
                'candidate_initializations': SPECS,
                'normalization': 'mean and population standard deviation from fitting observations only; frozen during evaluation',
                'intervals': 'nominal 95% future-observation Gaussian intervals including learned white noise; no parameter uncertainty',
                'update': 'exact Gaussian conditioning on revealed observations; no kernel hyperparameter optimization during evaluation',
                'source_sha256': {p: digest(ROOT/p) for p in ['scripts/gp_forecasting.py', 'scripts/run_gp_experiment.py']},
                'data_sha256': digest(data_path)}
    path = OUT/'protocol.json'
    if path.exists() and json.loads(path.read_text()) != protocol:
        raise RuntimeError('GP protocol or inputs changed: preserve existing results and use a fresh output folder.')
    path.write_text(json.dumps(protocol, indent=2))  # Written before new evaluations.
    train = y.loc[:'2022-12-31']
    validation = y.loc[:'2023-12-31']  # No 2024 temperatures enter selection.
    val_scores, kernels = [], {}
    for spec in SPECS:
        name = spec['name']
        print('Fitting', name, flush=True)
        kernel, meta = estimate(train, make_kernel(spec['family'], spec['short_scale'], spec['periodic_scale']), OUT/f'{name}_train_fit.json')
        kernels[name] = (kernel, meta)
        if not meta['converged']:
            print('Excluded nonconverged candidate', name, flush=True)
            continue
        forecasts = rolling_gp(validation, kernel, meta['mean_c'], meta['scale_c'], '2023-01-01')
        forecasts.to_csv(OUT/f'{name}_validation.csv', index=False)
        rows = [{'model': name, 'family': spec['family'], **m} for m in probabilistic_metrics(forecasts)]
        val_scores.extend(rows)
        print(name, 'validation RMSE', [round(m['rmse'], 4) for m in rows], flush=True)
    scores = pd.DataFrame(val_scores)
    scores.to_csv(OUT/'validation_metrics.csv', index=False)
    means = scores.groupby(['family', 'model']).rmse.mean().reset_index()
    selected = means.loc[means.groupby('family').rmse.idxmin()].copy()
    if set(selected.family) != {'rbf', 'periodic', 'composite'}:
        raise RuntimeError('A kernel family has no eligible fit; stop before test comparison.')
    selected.rename(columns={'rmse': 'mean_validation_rmse'}, inplace=True)
    selected.to_csv(OUT/'selected_models.csv', index=False)  # Freeze before looking at new 2024 forecasts.
    test_scores = []
    for row in selected.itertuples():
        name = row.model
        print('Refitting through 2023:', name, flush=True)
        fitted_kernel, _ = kernels[name]
        kernel, meta = estimate(validation, fitted_kernel, OUT/f'{name}_refit.json')
        if not meta['converged']:
            raise RuntimeError('Selected GP refit failed; stop before evaluation.')
        forecast = rolling_gp(y, kernel, meta['mean_c'], meta['scale_c'], '2024-01-01')
        baseline = pd.read_csv(ROOT/'reports/test/combined_K3_101.csv', parse_dates=['origin', 'target'])
        pd.testing.assert_frame_equal(forecast[['origin', 'target', 'horizon', 'actual']],
                                      baseline[['origin', 'target', 'horizon', 'actual']])
        forecast.to_csv(OUT/f'{name}_test.csv', index=False)
        rows = [{'model': name, 'family': row.family, **m} for m in probabilistic_metrics(forecast)]
        test_scores.extend(rows)
        print(name, '2024 retrospective RMSE', [round(m['rmse'], 4) for m in rows], flush=True)
    pd.DataFrame(test_scores).to_csv(OUT/'test_metrics.csv', index=False)
    (OUT/'environment.json').write_text(json.dumps({'python': sys.version, 'platform': platform.platform(),
        'numpy': np.__version__, 'pandas': pd.__version__, 'scipy': scipy.__version__,
        'scikit_learn': sklearn.__version__}, indent=2))
    print('Saved GP extension; original validation/test files unchanged.', flush=True)


if __name__ == '__main__':
    with threadpool_limits(limits=2):
        main()
