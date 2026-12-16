"""
CardioSense AI
ECG Signal Processing Module

Original preprocessing and feature extraction
functions used during model development.

For research and educational use only.
Not intended for clinical diagnosis.
"""

import numpy as np
import pandas as pd
import neurokit2 as nk

from scipy.signal import butter, sosfiltfilt
from scipy.stats import skew, kurtosis

def clean_ecg(ecg_signal, fs=360):

    sos = butter(
        N=4,
        Wn=[0.5, 40],
        btype="bandpass",
        fs=fs,
        output="sos"
    )

    cleaned_signal = sosfiltfilt(
        sos,
        ecg_signal
    )

    return cleaned_signal

def segment_heartbeat(ecg_signal, peak, fs=360):

    before = int(0.25 * fs)
    after = int(0.40 * fs)

    start = peak - before
    end = peak + after

    if start < 0 or end > len(ecg_signal):
        return None

    segment = ecg_signal[start:end]

    if not np.isfinite(segment).all():
        return None

    return segment

def extract_features(
    beat,
    previous_rr,
    next_rr,
    local_rr,
    fs=360
):

    beat = np.asarray(beat, dtype=float)

    center = int(0.25 * fs)

    features = {

        # Statistical features

        "Mean": np.mean(beat),
        "Median": np.median(beat),
        "Std": np.std(beat),
        "Variance": np.var(beat),
        "Minimum": np.min(beat),
        "Maximum": np.max(beat),
        "Range": np.ptp(beat),
        "RMS": np.sqrt(np.mean(beat ** 2)),
        "Energy": np.sum(beat ** 2),
        "Skewness": skew(beat),
        "Kurtosis": kurtosis(beat),

        # Morphological features

        "R_Amplitude": beat[center],
        "Absolute_Mean": np.mean(np.abs(beat)),
        "Waveform_Length": np.sum(
            np.abs(np.diff(beat))
        ),
        "Area": np.sum(np.abs(beat)) / fs,
        "Maximum_Slope": np.max(
            np.abs(np.diff(beat))
        ) * fs,

        # Temporal features

        "Previous_RR": previous_rr,
        "Next_RR": next_rr,
        "Local_RR": local_rr,

        "RR_Ratio": (
            previous_rr / next_rr
            if next_rr > 0 else np.nan
        ),

        "Heart_Rate": (
            60 / previous_rr
            if previous_rr > 0 else np.nan
        ),

        "RR_Difference": next_rr - previous_rr
    }

    return features

def process_ecg_signal(ecg_signal, fs=360):

    # Validate input

    ecg_signal = np.asarray(
        ecg_signal,
        dtype=float
    )

    if ecg_signal.ndim != 1:
        raise ValueError(
            "A single ECG lead is required."
        )

    if fs != 360:
        raise ValueError(
            "Sampling frequency must be 360 Hz."
        )

    if len(ecg_signal) < fs * 10:
        raise ValueError(
            "At least 10 seconds of ECG is required."
        )

    if not np.isfinite(ecg_signal).all():
        raise ValueError(
            "ECG contains invalid numerical values."
        )

    if np.std(ecg_signal) < 1e-8:
        raise ValueError(
            "ECG signal is flat or unusable."
        )

    # Filter ECG

    filtered = clean_ecg(ecg_signal, fs)

    # Detect R-peaks

    _, info = nk.ecg_peaks(
        filtered,
        sampling_rate=fs,
        method="neurokit",
        correct_artifacts=False
    )

    peaks = np.unique(
        np.asarray(
            info["ECG_R_Peaks"],
            dtype=int
        )
    )

    if len(peaks) < 3:
        raise ValueError(
            "Insufficient detected heartbeats."
        )

    feature_rows = []

    # Process detected heartbeats

    for peak_index in range(
        1, len(peaks) - 1
    ):

        peak = peaks[peak_index]

        beat = segment_heartbeat(
            filtered,
            peak,
            fs
        )

        if beat is None:
            continue

        # Original RR calculations

        previous_rr = (
            peaks[peak_index] -
            peaks[peak_index - 1]
        ) / fs

        next_rr = (
            peaks[peak_index + 1] -
            peaks[peak_index]
        ) / fs

        local_rr = np.mean(
            np.diff(
                peaks[
                    max(0, peak_index - 5):
                    peak_index + 1
                ]
            ) / fs
        )

        features = extract_features(
            beat,
            previous_rr,
            next_rr,
            local_rr,
            fs
        )

        # Reject invalid feature rows

        if not np.isfinite(
            list(features.values())
        ).all():
            continue

        features["Sample_Position"] = int(peak)

        features["Time_Seconds"] = float(
            peak / fs
        )

        feature_rows.append(features)

    processed_features = pd.DataFrame(
        feature_rows
    )

    if processed_features.empty:
        raise ValueError(
            "No valid heartbeats could be processed."
        )

    return {

        "raw_signal": ecg_signal,

        "filtered_signal": filtered,

        "r_peaks": peaks,

        "features": processed_features,

        "sampling_frequency": fs,

        "duration_seconds": len(ecg_signal) / fs,

        "detected_heartbeats": len(peaks),

        "processed_heartbeats": len(
            processed_features
        ),

        "skipped_heartbeats": (
            len(peaks) - len(processed_features)
        )
    }

