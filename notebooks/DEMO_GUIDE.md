# GP demo guide

Laman Mirzayeva and Jiayu Tian.

Open `temperature_forecasting_demo.ipynb`, the current executed GP-centered demo. Install root requirements first. Use the submission ZIP for cached inputs, or run `python scripts/prepare_data.py` from a GitHub checkout.

Run all cells in order. They load the protocol and kernel metadata, display validation and all baseline comparisons, reconstruct a forecast using only observations through `ORIGIN`, and show uncertainty and seasonal results. Change `ORIGIN` between 2023-12-31 and 2024-12-24 to explore the saved test window. The reconstruction does not optimize new hyperparameters; it checks direct GP conditioning against the efficient rolling predictions.

`python scripts/build_demo.py` rebuilds the notebook source and clears its outputs. Follow it with `python scripts/execute_demo.py` to execute all five code cells and save actual tables, figures, and assertion results. No Jupyter server is required for this command. The `build_gp_demo.py` and `execute_gp_demo.py` files implement these entry points.

The composite adds periodic and Matérn covariance plus observation noise within one GP. The existing Fourier–ARMA is a separate statistical baseline. The study remains retrospective, and a tiny seven-day difference does not establish superiority. Winter seven-day coverage is 87.1% despite 95.8% annual coverage.
