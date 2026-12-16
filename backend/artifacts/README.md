# CardioSense AI

## ECG Signal Processing and Intelligent
## Arrhythmia Detection System

Research and educational prototype.

## Dataset

MIT-BIH Arrhythmia Database
https://physionet.org/content/mitdb/1.0.0/

## Model

Optimized Logistic Regression

- 17 numerical ECG features
- Median imputation
- StandardScaler
- C = 0.01
- Balanced class weights
- 10 machine learning models compared
- 4-fold patient-independent cross-validation

## Feature-Level Test Performance

- Accuracy: 86.28%
- Macro F1: 51.89%
- Weighted F1: 91.51%
- Balanced accuracy: 65.05%

## End-to-End System Performance

- Detection sensitivity: 99.41%
- Detection precision: 99.23%
- Detection F1: 99.32%
- Reference beat correct classification: 85.69%
- Macro F1: 51.30%
- Balanced accuracy: 64.77%

## Supported ECG Input

- CSV file with ECG column
- Single MLII lead
- Sampling frequency: 360 Hz
- Amplitude unit: mV
- Minimum recording duration: 10 seconds
- Offline processing

## Deployment Files

ecg_arrhythmia_model.pkl
feature_schema.json
model_metadata.json
requirements.txt
environment.json

## Python Processing Package

processing/ecg_processor.py
processing/ecg_predictor.py
processing/ecg_explainer.py

## Output Classes

N: Normal and bundle branch block
S: Supraventricular ectopic
V: Ventricular ectopic
F: Fusion

## Limitations

- Severe class imbalance
- Low S-class precision
- Zero F-class recall on independent test data
- Uncalibrated model probability estimates
- No external dataset validation
- Q-class heartbeats outside model scope
- Basic signal validation only
- Not suitable for clinical diagnosis

## Planned Application Architecture

Next.js frontend
FastAPI backend
ECG signal processing package
Saved machine learning pipeline
Explainable AI module
