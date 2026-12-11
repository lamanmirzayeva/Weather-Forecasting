# Document verification

The current LaTeX compiles successfully. The exported PDF has ten pages: nine pages of main text and references on page 10. Author order is Laman Mirzayeva followed by Jiayu Tian. All ten pages were rendered and visually reviewed for layout, equations, table/figure fit, and legibility.

The canonical scientific evidence is the saved prediction CSVs. `scripts/verify_submission.py` recomputes point/probabilistic metrics, checks matching targets and frozen hashes, and verifies document-copy identity. The final document hashes and page-count receipt are in `reports/final/document_verification.json`. These checks establish artifact consistency; course evaluation remains the instructor’s responsibility.
