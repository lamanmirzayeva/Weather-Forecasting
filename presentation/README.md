# GP presentation

Authors: Laman Mirzayeva and Jiayu Tian, in that order.

`CPTS570_GP_Temperature_Forecasting.pptx` is the current 12-slide presentation. Its matching PDF is convenient for viewing. The PowerPoint has editable charts and tables and native speaker notes. The PDF is a faithful raster export of the slide renders, so edit the PowerPoint when changing content.

The deck follows the supplied WSU presentation's Aptos typography, crimson cover/body accents, gray panels, footer, and wide aspect ratio. Its content now centers on the composite GP, retaining earlier models as baselines. It includes the research question/objectives, data, kernel design, learning, rolling evaluation, validation, results, uncertainty, seasonal limitations, code/demo, and conclusions. It includes no hypothesis slide. Prepare an 8-minute talk and reserve 2 minutes for questions.

`build_presentation.mjs` is the editable slide builder. It uses the Codex bundled Artifact Tool and local skill helpers, so its import paths must be adapted on a different installation. Scientific model implementation remains entirely Python. The builder reads `reports/final/summary.json` and prediction CSVs, renders slides under `tmp/final_slides`, validates a new export, then updates the canonical PowerPoint. It deliberately writes a fresh validation file on each build. Embedded chart values round source numbers to six decimals for spreadsheet portability; report tables use the full saved results.

After building slides and compiling the paper, `python scripts/finalize_documents.py` writes the matching slide PDF and verifies the paper page count. Optional rendering dependencies are in `requirements-documents.txt`. PDFs and PowerPoints are copied byte-for-byte into `output` for handoff.
