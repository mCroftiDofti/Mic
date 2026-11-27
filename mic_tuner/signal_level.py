"""Helpers for gain, clipping protection and level measurement."""

import numpy as np

SILENCE_FLOOR_DB = -96.0


def convert_decibels_to_linear_factor(gain_db):
    """Convert a gain in decibels to a linear amplitude factor."""
    return 10.0 ** (gain_db / 20.0)


def apply_gain(input_samples, gain_db):
    """Amplify or attenuate samples by the given gain in decibels."""
    return input_samples * convert_decibels_to_linear_factor(gain_db)


def limit_to_full_scale(input_samples):
    """Hard-clip samples to the valid range [-1.0, 1.0] to avoid wrap-around distortion."""
    return np.clip(input_samples, -1.0, 1.0)


def calculate_peak_decibels(input_samples):
    """Return the peak level of a block in dBFS, never lower than the silence floor."""
    if len(input_samples) == 0:
        return SILENCE_FLOOR_DB
    peak_amplitude = float(np.max(np.abs(input_samples)))
    if peak_amplitude <= 0.0:
        return SILENCE_FLOOR_DB
    return max(20.0 * np.log10(peak_amplitude), SILENCE_FLOOR_DB)
