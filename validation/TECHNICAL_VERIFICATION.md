# CardioSense AI — technical verification record

## Fresh offline tests

| Test | Status | Evidence |
|---|---|---|
| model_reference | FAIL | AttributeError("'SimpleImputer' object has no attribute '_fill_dtype'") |
| png_103 | PASS | {'correlation': 0.9825855301453297, 'centered_rmse_mV': 0.060061267632227064, 'coverage': 0.9774305555555556, 'samples': 3600} |
| png_106 | PASS | {'correlation': 0.9850245042596867, 'centered_rmse_mV': 0.06878542473981769, 'coverage': 0.98125, 'samples': 3600} |
| png_228 | PASS | {'correlation': 0.9903883466044147, 'centered_rmse_mV': 0.02492798496885415, 'coverage': 0.9996527777777777, 'samples': 3600} |
| pdf_103 | PASS | {'correlation': 0.9755588819836842, 'centered_rmse_mV': 0.06984993623206166, 'coverage': 0.9787849566055931, 'samples': 3600} |
| pdf_106 | PASS | {'correlation': 0.9780120520644928, 'centered_rmse_mV': 0.08263928108806722, 'coverage': 0.9821600771456124, 'samples': 3600} |
| pdf_228 | PASS | {'correlation': 0.9879241444251968, 'centered_rmse_mV': 0.027899458893996355, 'coverage': 1.0, 'samples': 3600} |
| python_syntax | PASS | True |

Model SHA-256: `eec5ade212c536e5d6e9fc2028e836a928304e6364d1622d8c05ef2f7e91d4f7`

## Existing evidence (not rerun here)
- saved_model: PASS in archived backend validation.
- demo_regression: PASS in archived backend validation.
- invalid_inputs: PASS in archived backend validation.
- external_execution: PASS in archived backend validation.
- Archived frontend build exit code: 0.
- User reported current Mac npm audit: zero vulnerabilities; archived audit predates that run and is not clean.
- User confirmed image/PDF execution and CSV/PDF report export. Exact manual CSV prediction counts not supplied.

## Outstanding / blocked
- Full API regression and TXT/XLSX end-to-end tests: missing NeuroKit2/WFDB and incompatible scikit-learn in this runtime.
- Fresh clean installation, theme/history browser checks and Python dependency security audit not verified.
- No real hospital ECG validation; controlled reconstruction uses known crop and scale, median-centered amplitude.
- No source or model changes made in this verification. The local Mac upload patch is not part of the original ZIP.
- Offline reconstruction acceptance thresholds were selected for this check, not clinical standards.
