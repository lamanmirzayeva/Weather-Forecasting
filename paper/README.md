# Research paper

Authors: **Laman Mirzayeva**, then **Jiayu Tian**.

The current paper is `CPTS570_GP_Temperature_Forecasting.pdf`. `main.tex` is its full LaTeX source and uses the unmodified `neurips_2025.sty` supplied for class. Main content occupies pages 1–9; references begin on page 10.

The composite Gaussian process is the main method. RBF/periodic GPs and existing statistical models are comparators. The paper covers motivation, related work, data, kernel definitions, marginal likelihood, posterior conditioning, chronological selection, empirical evaluation, and limitations. It reports the GP comparison as retrospective.

Run `python scripts/prepare_final_assets.py` from the root to regenerate tables and vector figures from frozen results. Then compile `main.tex` from this folder, for example `tectonic main.tex`, or upload this folder to Overleaf and select `main.tex`. Compile twice with other engines to resolve references. After compilation, copy `main.pdf` to the canonical filename and matching `output/pdf` path. `scripts/finalize_documents.py` automates that export and page checks after the slide render step; its optional dependencies are in `requirements-documents.txt`.

Tables are generated, so change experimental outputs through a new documented protocol rather than editing displayed scores independently. Exact observed-data and experiment code hashes remain in `reports`.
