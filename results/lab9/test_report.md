# Lab 9 verification report

## Automated tests

Command: `python -m pytest -v`

Result: **17 passed**, 0 failed (2.62 seconds).

One non-failing Seaborn `PendingDeprecationWarning` is emitted by the boxplot test (`vert` will be deprecated; use `orientation`). The test suite also includes a GUI smoke test, which skips only when Tk/display is unavailable.

## Reproducible outputs

Command: `python other\run_submission.py`

Result: completed successfully; 20,620 rows remain after the documented cleaning flow. Verified outputs:

- `cleaned.csv` (2,021,310 bytes)
- `audit_report.txt` (1,385 bytes)
- `hist_MedInc.png` (24,240 bytes)
- `scatter_AveRooms_AveBedrms.pdf` (288,283 bytes)

The CSV is generated from the included California Housing data. Invalid numeric values are explicitly converted to missing before the selected median imputation and range rules; IQR outliers are flagged and retained.
