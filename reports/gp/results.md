# Gaussian-process extension: retrospective temperature forecasting

This extension was designed after the original 2024 results were examined. 2023 determines GP selection, but the additional 2024 comparison is retrospective. It is not a new untouched test.

## Connection to the supplied GP lecture

The implementation uses a GP prior, a positive-semidefinite kernel matrix, Gaussian conditioning, and log-marginal-likelihood optimization, as discussed in lecture slides 13-29. It uses Cholesky solves rather than explicit matrix inversion. The latent posterior variance is K** - K*X (KXX + noise I)^(-1) KX*. Future-observation intervals add noise variance.

## Models and kernel

The lecture RBF baseline is amplitude × RBF + WhiteKernel. A periodic GP provides a seasonal-only comparison. The composite GP uses amplitude × periodic + amplitude × Matérn(ν=1.5) + WhiteKernel. The annual period is fixed at 365.25 days. The white-noise term belongs to the observation covariance, rather than a smooth latent component.

Each fit centers and scales responses using its fitting observations only. Five initial candidate fits comprise one RBF, one periodic, and three composite initializations. Within each family, selection minimizes the equally weighted mean validation RMSE at 1 and 7 days. All five initial fits and three selected refits converged.

Selected composite initialization: `gp_composite_a`. After refitting through 2023, the periodic length scale is 1.3802 (phase units), the Matérn length scale is 1.8769 days, and the observation-noise variance is 0.002689 in normalized response units. The full fitted parameters are in `gp_composite_a_refit.json`.

## Chronological evaluation

Fit 2019-2022, validate 2023, refit through 2023, then fix all kernel parameters, response mean, and response scale during evaluation. At each daily origin, issue both forecasts before incorporating the next temperature. Missing observations are omitted with their absolute calendar coordinates preserved. Targets match the original models: 366 one-day and 360 seven-day predictions.

The exact rolling implementation factors the date-only covariance once. Leading Cholesky blocks equal the factors available at each historical origin. Forecasts use only previously revealed innovations. Future target values never enter earlier forecasts.

## Results

| Model | Horizon | RMSE °C | MAE °C | Coverage | Width °C | Gaussian NLPD |

|---|---:|---:|---:|---:|---:|---:|

| Fourier + ARMA | 1 | 2.405 | 1.815 | 93.7% | 9.295 | 2.297 |

| Fourier + ARMA | 7 | 4.019 | 3.022 | 95.6% | 14.856 | 2.813 |

| Composite GP | 1 | 2.412 | 1.815 | 93.7% | 9.356 | 2.300 |

| Composite GP | 7 | 4.017 | 3.023 | 95.8% | 14.957 | 2.812 |

| Periodic GP | 1 | 3.991 | 2.964 | 95.9% | 14.786 | 2.806 |

| Periodic GP | 7 | 4.089 | 3.044 | 95.6% | 14.788 | 2.834 |

| RBF GP | 1 | 2.947 | 2.325 | 96.2% | 11.779 | 2.500 |

| RBF GP | 7 | 8.339 | 6.837 | 94.4% | 28.921 | 3.556 |

The composite GP has one-day RMSE 2.412°C versus 2.405°C for Fourier-ARMA. At seven days the corresponding values are 4.017°C and 4.019°C, a difference of 0.0021°C. This does not establish a meaningful or statistically significant advantage. The RBF-only GP has poor week-ahead accuracy, supporting explicit seasonal structure within this comparison.

Composite-GP seven-day winter coverage is 87.1% and winter RMSE is 5.699°C. This standard GP still assumes constant observation noise and Gaussian distributions; adding kernels does not automatically solve winter calibration.

![Retrospective GP accuracy](gp_accuracy.png)

![Composite GP forecasts and intervals](gp_intervals.png)

## Reproduction

From the project root: `python scripts/run_gp_experiment.py`, `python scripts/summarize_gp.py`, and `python -m unittest discover -s scripts -p test_gp_forecasting.py`. The saved protocol checks code/data hashes before reusing fits. The original 83-candidate experiment and its frozen results remain separate.

Open `notebooks/temperature_forecasting_demo.ipynb` for the kernel definitions, validation, result comparison, and independently reconstructed forecast.

## References

- Nghia Hoang. Gaussian Processes: Theory & Applications. Supplied CPTS 570 lecture, slides 13-29 and 36. The lecture PDF is not redistributed.

- scikit-learn Gaussian-process regression documentation: https://scikit-learn.org/stable/modules/gaussian_process.html

- Kernel construction and GP forecasting example: https://scikit-learn.org/stable/auto_examples/gaussian_process/plot_gpr_co2.html

The composite kernel represents annual recurrence and local dependence within one Gaussian process.
