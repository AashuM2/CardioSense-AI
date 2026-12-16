# Demonstration and viva

**Opening:** CardioSense AI is an educational offline ECG beat classification system. We compare ten classical models and deploy a balanced Logistic Regression pipeline.

**Demo:** Overview → ECG Analysis → Demo 228 → waveform → Explore beats → XAI → Reports → CSV/PDF. Show 75 detected and 73 classified beats (28 N, 31 S, 14 V, 0 F).

**Questions**

- Why patient split? To avoid leakage between beats from the same person.
- Why macro F1? It weights each class equally despite imbalance.
- Why lower accuracy than baseline? The baseline predicts only N; balanced training improves minority recognition at the cost of false positives.
- Why filter? Reduce baseline drift and high-frequency noise.
- Why offline? Next RR and zero-phase filtering need future samples.
- Why Logistic Regression? Highest initial validation macro F1 and interpretable coefficients.
- What is external validation? Testing on INCART, a different dataset and lead configuration; reference classification 65.38%.
- Is this diagnostic? No; low S/F precision, uncalibrated scores and no clinical validation.
- Why FastAPI and Next.js? Separate Python inference from interactive browser UI.
- How does image digitization work? Manual crop and pixel calibration, trace extraction and resampling; experimental.
