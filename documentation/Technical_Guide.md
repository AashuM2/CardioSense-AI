# CardioSense AI — technical guide

## Dataset sources
MIT-BIH: https://physionet.org/content/mitdb/1.0.0/

INCART: https://physionet.org/content/incartdb/1.0.0/

Check current dataset license and attribution on source pages; not independently verified. WFDB .dat signal, .hea metadata, .atr annotations. Raw datasets not included.

## Input dictionary
`ECG`: numeric amplitude, one lead; `Time_Seconds`: optional uniform timestamps. `fs`: Hz; `lead`: MLII or experimental II; `unit`: mV/uV/V.

## Feature schema (ordered)
1. Mean
2. Median
3. Std
4. Minimum
5. Range
6. Skewness
7. Kurtosis
8. R_Amplitude
9. Absolute_Mean
10. Waveform_Length
11. Maximum_Slope
12. Previous_RR
13. Next_RR
14. Local_RR
15. RR_Ratio
16. Heart_Rate
17. RR_Difference

Definitions: Mean/Median/Std/Minimum/Range describe beat amplitude in mV; Skewness/Kurtosis dimensionless; R_Amplitude is center sample; Absolute_Mean is mean absolute amplitude; Waveform_Length is sum of absolute differences; Maximum_Slope is maximum absolute difference times fs (mV/s); Previous_RR/Next_RR/Local_RR/RR_Difference in seconds; RR_Ratio dimensionless; Heart_Rate in bpm.

## API
GET /health, /overview, /sample/{record}, /asset/{folder}/{name}; POST /analyze (multipart file, fs, lead, unit), /preview (file, page), /digitize (file, page, crop JSON, seconds, mv_per_pixel, lead), /explain (17-feature JSON). Invalid input returns 422; oversized upload 413. See FastAPI /docs on localhost:8000.

## Installation
See Application/README.md and Start.command. Python 3.13 and Node compatible with Next 16; exact model dependency pins in artifacts/requirements.txt. Only load trusted PKL.

## Evidence
Evidence/validation contains archived Mac results; Evidence/offline contains controlled reconstruction checks. Final source includes the user-tested upload patch; fresh packaged build not rerun here. Original training notebook not available.
