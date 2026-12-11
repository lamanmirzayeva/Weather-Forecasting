"""Exact GP conditioning for chronological forecasts with frozen hyperparameters.

The covariance factor depends only on dates and fitted kernel parameters. Its
leading blocks equal factors computed separately at each historical origin.
Only innovations computed from already revealed observations enter a forecast.
This avoids hundreds of redundant GP factorizations without using future targets.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.linalg import cholesky, solve_triangular
from scipy.stats import norm
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import (
    ConstantKernel, ExpSineSquared, Matern, RBF, WhiteKernel,
)

JITTER = 1e-8  # Numerical regularization, separate from learned observation noise.
Z95 = float(norm.ppf(.975))


def elapsed_days(dates):
    """Absolute elapsed calendar days; missing observations never close a gap."""
    return ((pd.DatetimeIndex(dates)-pd.Timestamp('2019-01-01')).days
            .to_numpy(dtype=float).reshape(-1, 1))


def make_kernel(family='composite', short_scale=7., periodic_scale=1.):
    """K_y = K_periodic + K_Matern + sigma_noise^2 I for composite GP."""
    noise = WhiteKernel(.03, (1e-4, 2.))
    if family == 'rbf':
        return ConstantKernel(1., (1e-3, 100.))*RBF(short_scale, (.25, 730.))+noise
    annual = ConstantKernel(1., (1e-3, 100.))*ExpSineSquared(
        periodic_scale, 365.25, length_scale_bounds=(.05, 5.),
        periodicity_bounds='fixed')
    if family == 'periodic':
        return annual+noise
    if family != 'composite':
        raise ValueError(f'Unknown kernel family: {family}')
    local = ConstantKernel(.2, (1e-3, 100.))*Matern(
        short_scale, (.25, 90.), nu=1.5)
    return annual+local+noise


def fit_gp(y, kernel, optimizer):
    """Training-only normalization, jointly fitted covariance hyperparameters."""
    observed = y.dropna()
    mean, scale = float(observed.mean()), float(observed.std(ddof=0))
    if not scale > 0:
        raise ValueError('Nonconstant training observations required')
    model = GaussianProcessRegressor(kernel=kernel, alpha=JITTER,
                                     normalize_y=False, optimizer=optimizer,
                                     n_restarts_optimizer=0)
    model.fit(elapsed_days(observed.index), (observed.to_numpy()-mean)/scale)
    return model, mean, scale


def rolling_gp(y, kernel, mean, scale, start, end=None):
    """Forecast exactly h=1,7 days ahead; reveal observations after forecasting.

    The prior mean and response scale are held fixed at their fitting values.
    Returned variance is for future noisy observations, including WhiteKernel;
    numerical JITTER is included only in the conditioning covariance.
    """
    start = pd.Timestamp(start)
    end = pd.Timestamp(end) if end else y.index.max()
    observed = y.loc[:end].dropna()
    dates = observed.index
    x = elapsed_days(dates)
    covariance = kernel(x)
    factor = cholesky(covariance+JITTER*np.eye(len(x)), lower=True,
                      check_finite=False)
    z = (observed.to_numpy()-mean)/scale
    innovations = np.zeros(len(x))
    n = int(dates.searchsorted(start))
    innovations[:n] = solve_triangular(factor[:n, :n], z[:n], lower=True,
                                      check_finite=False)
    location = {date: i for i, date in enumerate(dates)}
    rows = []
    for origin in pd.date_range(start-pd.Timedelta(days=1), end-pd.Timedelta(days=1)):
        assert n == int(dates.searchsorted(origin, side='right'))
        for horizon in (1, 7):
            target = origin+pd.Timedelta(days=horizon)
            if target > end or target not in location:
                continue
            j = location[target]
            projection = factor[j, :n]
            predicted = mean+scale*float(projection@innovations[:n])
            variance = float(covariance[j, j]-projection@projection)
            if variance < -1e-8:
                raise ArithmeticError('Negative GP predictive variance')
            std = scale*np.sqrt(max(variance, 0.))
            rows.append({'origin': origin, 'target': target, 'horizon': horizon,
                         'actual': float(observed.iloc[j]), 'prediction': predicted,
                         'std': std, 'lower': predicted-Z95*std,
                         'upper': predicted+Z95*std})
        # Only now reveal the next observation; missing calendar days stay absent.
        next_date = origin+pd.Timedelta(days=1)
        if next_date in location:
            j = location[next_date]
            assert j == n
            innovations[n] = (z[n]-factor[n, :n]@innovations[:n])/factor[n, n]
            n += 1
    return pd.DataFrame(rows)


def predict_at_origin(y, kernel, mean, scale, origin, horizons=(1, 7)):
    """Independent sklearn reconstruction for a chosen origin, without tuning."""
    history = y.loc[:pd.Timestamp(origin)].dropna()
    model = GaussianProcessRegressor(kernel=kernel, optimizer=None, alpha=JITTER,
                                     normalize_y=False)
    model.fit(elapsed_days(history.index), (history.to_numpy()-mean)/scale)
    targets = pd.DatetimeIndex([pd.Timestamp(origin)+pd.Timedelta(days=h) for h in horizons])
    pred, std = model.predict(elapsed_days(targets), return_std=True)
    return pd.DataFrame({'target': targets, 'prediction': mean+scale*pred,
                         'std': scale*std})


def probabilistic_metrics(frame):
    """Error, noisy-observation coverage/width, and Gaussian NLPD in Celsius."""
    rows = []
    for horizon, group in frame.groupby('horizon'):
        g = group.dropna(subset=['actual', 'prediction'])
        err = g.prediction-g.actual
        std = (g['std'] if 'std' in g else (g.upper-g.lower)/(2*Z95))
        valid = std.notna() & (std > 0)
        rows.append({'horizon': int(horizon), 'n': len(g),
                     'rmse': float(np.sqrt(np.mean(err**2))),
                     'mae': float(np.mean(np.abs(err))),
                     'coverage': float(((g.actual>=g.lower)&(g.actual<=g.upper)).mean())
                         if g.lower.notna().any() else np.nan,
                     'mean_width': float((g.upper-g.lower).mean()),
                     'nlpd': float(np.mean(.5*np.log(2*np.pi*std[valid]**2)
                                          +.5*(err[valid]/std[valid])**2))
                         if valid.any() else np.nan})
    return rows
