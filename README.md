# Daily Temperature Forecasting with Composite Gaussian Processes

**Laman Mirzayeva and Jiayu Tian**  
Washington State University, CPTS 570, Fall 2026.

The main method is Gaussian-process regression with annual periodic and local Matérn 3/2 covariance, plus independent observation noise. RBF-only and periodic-only GPs assess kernel design. Our existing persistence, Fourier-only, ARIMA, and Fourier–ARMA models remain statistical baselines.

## Current deliverables

- [Paper PDF](paper/CPTS570_GP_Temperature_Forecasting.pdf): nine pages of main text, followed by references on page 10.
- [Paper LaTeX](paper/main.tex), using the unmodified NeurIPS 2025 style.
- [Presentation PowerPoint](presentation/CPTS570_GP_Temperature_Forecasting.pptx), with editable charts, tables, and speaker notes.
- [Presentation PDF](presentation/CPTS570_GP_Temperature_Forecasting.pdf), matching the slides.
- [Executed Python demo](notebooks/temperature_forecasting_demo.ipynb).
- [Complete submission ZIP](output/submission/CPTS570_Submission_Package.zip), including cached NOAA inputs for offline reproduction.

The main paper and deck incorporate the GP study. Older paper/deck drafts and the separate GP supplement are retired from the current repository. Original scientific baseline experiments remain in `reports/validation` and `reports/test`.

## Data and protocol

NOAA GSOD daily mean temperatures, station **72785794129**, Pullman/Moscow Regional Airport, 2019–2024. There are 2,192 calendar dates and 2,191 observations; December 31, 2021 is missing. Conversion is Fahrenheit to Celsius. Missing dates retain their calendar spacing and are not imputed. Temperature is the only meteorological input.

Fit on 2019–2022, validate on 2023, refit through 2023, then evaluate daily rolling origins in 2024. Parameters and response normalization remain fixed during evaluation; only the available conditioning history grows. All models share 366 one-day and 360 seven-day targets. Validation selects configurations by the equal-weight average RMSE across horizons.

**Study status:** the GP was developed after the original 2024 baseline outcomes were examined. Its 2024 comparison is retrospective, even though individual forecasts use only past observations. A genuinely new prospective test is future work.

## Main results

| Model | 1-day RMSE °C | 7-day RMSE °C |
|---|---:|---:|
| Composite GP | 2.412 | 4.017 |
| Periodic GP | 3.991 | 4.089 |
| RBF GP | 2.947 | 8.339 |
| Fourier–ARMA | 2.405 | 4.019 |
| Fourier only | 4.003 | 4.034 |
| Nonseasonal ARIMA | 2.486 | 4.903 |
| Persistence | 2.578 | 5.556 |

Composite GP accuracy is comparable to Fourier–ARMA, with no clear seven-day advantage. Its nominal 95% observation intervals cover 93.7% of one-day and 95.8% of seven-day targets. Seven-day winter coverage is only 87.1%. Intervals include observation noise but omit kernel-parameter uncertainty. Baseline normality/ARCH tests are not GP diagnostics.

Full RMSE, MAE, interval width, coverage, and negative log predictive density are in [comparison_metrics.csv](reports/gp/comparison_metrics.csv). Seasonal GP scores are in [seasonal_metrics.csv](reports/gp/seasonal_metrics.csv).

## Install and run

Use Python 3.11 or later. From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS/Linux activate with `source .venv/bin/activate` instead. The submission ZIP contains cached raw and processed data. A GitHub checkout omits these inputs; download and prepare them once:

```powershell
python scripts/prepare_data.py
```

The script reuses cached raw files when available. For byte-identical offline checks, use the ZIP's cached inputs. Upstream NOAA revisions can otherwise change data hashes.

To review saved experiments and run the demo without optimizing models:

```powershell
python scripts/verify_submission.py
python -m unittest discover -s scripts -p "test_*.py"
python scripts/execute_demo.py
jupyter lab notebooks/temperature_forecasting_demo.ipynb
```

The notebook reconstructs an actual GP forecast by direct scikit-learn conditioning on past data and checks it against saved rolling predictions.

## Reproduce experiments

The saved baseline outputs already support the GP comparison. To rerun those baselines:

```powershell
python scripts/validate_models.py
python scripts/summarize_validation.py
python scripts/evaluate_test.py
python scripts/summarize_test.py
```

To rerun the GP experiment, then regenerate publication tables and the notebook:

```powershell
python scripts/run_gp_experiment.py
python scripts/summarize_gp.py
python scripts/prepare_final_assets.py
python scripts/build_demo.py
python scripts/execute_demo.py
```

Exact GP fitting uses dense matrices and can take several minutes. Recorded source/data hashes prevent silently reusing incompatible fits. Optimization and software changes can alter final digits; frozen outputs are the publication reference. The 83 statistical candidate fits are separate from the five GP initial fits and three GP refits.

## Document builds and packaging

Compile `paper/main.tex` with a modern LaTeX engine (or upload the `paper` folder to Overleaf). The source uses the NeurIPS 2025 style. [Paper instructions](paper/README.md) explain the nine-page layout. [Presentation instructions](presentation/README.md) describe the WSU style and slide source.

```powershell
python scripts/package_submission.py
```

This recreates the ZIP and verifies every payload hash. It contains the current deliverables and cached inputs, excluding environments, compiler files, Git metadata, private lecture material, and retired drafts. No STAT 516 files belong to this CPTS 570 handoff.
