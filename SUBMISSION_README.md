# CPTS 570 submission

Laman Mirzayeva and Jiayu Tian.

Submit the repository link, or download `output/submission/CPTS570_Submission_Package.zip` and share it through the course's requested submission channel.

1. Paper: `paper/CPTS570_GP_Temperature_Forecasting.pdf` (9 main-text pages plus references on page 10). LaTeX is `paper/main.tex`.
2. Presentation: `presentation/CPTS570_GP_Temperature_Forecasting.pptx`. A matching PDF is beside it. The 12-slide deck includes speaker notes for preparation; rehearse for 8 minutes plus 2 minutes Q/A.
3. Code and demo: Python files in `scripts`, executed notebook in `notebooks/temperature_forecasting_demo.ipynb`, setup and commands in the root README.

The composite GP is the main method. Earlier statistical models are baselines. All displayed scores derive from saved predictions in `reports/gp`, `reports/test`, and `reports/validation`.

The GP comparison is retrospective because the original 2024 outcomes were viewed before GP development. This study status remains explicit in the report and slides.

The ZIP contains cached NOAA inputs for offline use. Install dependencies, run `python scripts/verify_submission.py`, then open the notebook. `MANIFEST.sha256` inside the archive covers every payload file. GitHub omits raw/processed data except inside this archive. Current PDF/PPTX copies in `output` match those in the paper/presentation folders.

Old paper/deck versions and the GP supplement have been removed from the current handoff. Their history remains in Git; no historical result files were retuned. Sharing a repository is not itself a submission to the instructor.
