"""
CardioSense AI
Automatic ECG Prediction Module

For research and educational use only.
Not intended for clinical diagnosis.
"""

import numpy as np
import pandas as pd

from . import ecg_processor

def predict_ecg_recording(
    ecg_signal,
    model,
    feature_columns,
    fs=360
):

    processed = ecg_processor.process_ecg_signal(
        ecg_signal,
        fs
    )

    features = processed["features"]

    X_input = features[
        feature_columns
    ].copy()

    predictions = model.predict(X_input)

    probabilities = model.predict_proba(
        X_input
    )

    results = features[
        ["Sample_Position", "Time_Seconds"]
    ].copy()

    mapping = {
        0: "N",
        1: "S",
        2: "V",
        3: "F"
    }

    results["Predicted_Class"] = [

        mapping[int(value)]

        for value in predictions
    ]

    for i, class_id in enumerate(
        model.classes_
    ):

        class_name = mapping[int(class_id)]

        results[
            f"Probability_{class_name}"
        ] = probabilities[:, i]

    results["Model_Probability"] = np.max(
        probabilities,
        axis=1
    )

    processed["predictions"] = results

    processed["class_distribution"] = {

        name: int(
            (results["Predicted_Class"] == name).sum()
        )

        for name in ["N", "S", "V", "F"]
    }

    return processed

