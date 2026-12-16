import numpy as np
import pandas as pd

def explain_prediction(
    sample,
    model,
    feature_columns
):

    sample = sample[feature_columns]

    if len(sample) != 1:
        raise ValueError(
            "Exactly one heartbeat is required."
        )

    classifier = model.named_steps["model"]

    imputer = model.named_steps["imputer"]

    scaler = model.named_steps["scaler"]

    imputed = imputer.transform(sample)

    standardized = scaler.transform(imputed)[0]

    probabilities = model.predict_proba(sample)[0]

    decision_scores = model.decision_function(
        sample
    )[0]

    predicted_class = model.predict(sample)[0]

    predicted_index = int(
        np.where(
            classifier.classes_ == predicted_class
        )[0][0]
    )

    runner_up_index = max(

        (
            i for i in range(len(probabilities))
            if i != predicted_index
        ),

        key=lambda i: decision_scores[i]
    )

    coefficient_difference = (

        classifier.coef_[predicted_index]

        -

        classifier.coef_[runner_up_index]
    )

    contributions = (
        standardized * coefficient_difference
    )

    intercept_difference = float(

        classifier.intercept_[predicted_index]

        -

        classifier.intercept_[runner_up_index]
    )

    reconstructed_margin = float(

        contributions.sum() +
        intercept_difference
    )

    actual_margin = float(

        decision_scores[predicted_index]

        -

        decision_scores[runner_up_index]
    )

    verified = bool(
        np.isclose(
            reconstructed_margin,
            actual_margin
        )
    )

    mapping = {
        0: "N",
        1: "S",
        2: "V",
        3: "F"
    }

    feature_contributions = []

    for i, feature in enumerate(feature_columns):

        feature_contributions.append({

            "feature": feature,

            "original_value": float(
                imputed[0][i]
            ),

            "standardized_value": float(
                standardized[i]
            ),

            "contribution": float(
                contributions[i]
            )
        })

    feature_contributions.sort(

        key=lambda item: abs(
            item["contribution"]
        ),

        reverse=True
    )

    return {

        "predicted_class":
            mapping[int(predicted_class)],

        "runner_up_class":
            mapping[int(
                classifier.classes_[runner_up_index]
            )],

        "model_probability":
            float(probabilities[predicted_index]),

        "class_probabilities": {

            mapping[int(label)]: float(prob)

            for label, prob in zip(
                classifier.classes_,
                probabilities
            )
        },

        "intercept_difference":
            intercept_difference,

        "score_margin":
            reconstructed_margin,

        "explanation_verified":
            verified,

        "feature_contributions":
            feature_contributions,

        "clinical_diagnosis": False
    }

