# CardioSense AI

ECG Signal Processing and Intelligent Arrhythmia Detection System

Python for Biomedical Engineering | Madhav Institute of Technology and Science, Gwalior

## About the project

This project studies automated heartbeat classification using ECG signals. It combines signal filtering, R-peak detection, feature extraction and machine learning with a web interface for reviewing predictions and explanations.

The final classifier is a class-weighted logistic regression pipeline using 17 features. It predicts four heartbeat categories (N, S, V and F). These categories describe beats, not a patient's overall health.

## Results

| Evaluation | Result |
| --- | ---: |
| Usable beats | 99,871 |
| Models compared | 10 |
| Held-out feature classification accuracy | 86.28% |
| Held-out macro F1 | 51.89% |
| Internal end-to-end R-peak detection F1 | 99.32% |
| External INCART reference classification | 65.38% |

External testing used 75 INCART recordings. External classification and internal feature classification use different evaluation protocols. S and F predictions have poor precision; the system is not suitable for clinical diagnosis.

## Repository guide

- [Training notebook](notebooks/CardioSense_Model_Training.ipynb): original experiments and saved outputs.
- [Backend](backend/): FastAPI, signal processing and inference.
- [Frontend](frontend/): Next.js interface.
- [Model and evaluation](backend/artifacts/): fitted pipeline, schema, plots and results.
- [Datasets](datasets/): sources and data notes.
- [Research](research/): literature references.
- [Documentation](documentation/): project report and technical guide.
- [Presentation](presentation/): college presentation.
- [Validation](validation/): offline verification evidence.

## Running locally

On macOS, with Python and Node.js installed, run `bash Start.command` from the repository root. See the [application instructions](documentation/Application_README.md) for details. Use `bash Check.command` and `bash Validate.command` for the provided checks. Only load trusted serialized model files.

## Limitations

This is an educational research prototype. Image/PDF digitization is experimental and has not been validated on real hospital reports. Model probabilities are not calibrated clinical confidence. External generalization, especially for S and F beats, requires further work.

## System workflow

```mermaid
flowchart TD
 A[ECG recording] --> B[Signal filtering]
 B --> C[R-peak detection]
 C --> D[Heartbeat segmentation]
 D --> E[Feature extraction]
 E --> F[Logistic regression pipeline]
 F --> G[Beat classification and explanations]
 G --> H[FastAPI and Next.js dashboard]
```

The model uses 17 morphology and timing features. The development and test sets are separated by patient groups to reduce leakage. The four output categories are N (normal-type), S (supraventricular ectopic), V (ventricular ectopic) and F (fusion).

## Model comparison

Initial validation results (before final tuning):

| Model | Accuracy | Macro F1 |
| --- | ---: | ---: |
| Logistic regression | 82.90% | 59.81% |
| Gaussian naive Bayes | 73.21% | 50.20% |
| AdaBoost | 84.86% | 49.90% |
| LightGBM | 78.10% | 45.27% |
| XGBoost | 80.48% | 45.07% |
| SVM | 84.61% | 44.04% |
| Decision tree | 82.63% | 42.86% |
| Random forest | 83.64% | 37.63% |
| Extra trees | 82.69% | 36.16% |
| KNN | 76.95% | 36.08% |

Logistic regression was selected using macro F1 rather than accuracy alone. The final pipeline includes median imputation, standardization and class weighting.

## Training in Colab

[Open the repository notebook in Colab](https://colab.research.google.com/github/AashuM2/CardioSense-AI/blob/main/notebooks/CardioSense_Model_Training.ipynb). Access to private repositories may require authorization. Saved outputs are retained; a fresh full run has not been verified.

## Evaluation evidence

See the [confusion matrix](backend/artifacts/evaluation/final_confusion_matrix.png), [test metrics](backend/artifacts/evaluation/final_test_metrics.csv) and [feature importance](backend/artifacts/explainability/global_feature_importance.png). The external evaluation archive is not currently included. Screenshots will be added when available.

## Credits

Academic project at Madhav Institute of Technology and Science, Gwalior. Repository maintainer: Aashu Singh Mevliya. Team credits are pending confirmation. See [data sources](datasets/README.md) and [research references](research/README.md).
