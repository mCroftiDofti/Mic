"""Calculates the frequency response curve of the high-pass filter for display."""

import numpy as np
from scipy import signal

from mic_tuner.high_pass_filter import design_high_pass_sections

DISPLAY_SAMPLE_RATE_HZ = 48000.0
LOWEST_DISPLAY_FREQUENCY_HZ = 20.0
HIGHEST_DISPLAY_FREQUENCY_HZ = 20000.0


def calculate_response_curve(cutoff_frequency_hz, slope_db_per_octave, point_count=200):
    """Return (frequencies_hz, magnitudes_db) on a logarithmic frequency grid."""
    frequencies_hz = np.geomspace(
        LOWEST_DISPLAY_FREQUENCY_HZ, HIGHEST_DISPLAY_FREQUENCY_HZ, point_count
    )
    filter_sections = design_high_pass_sections(
        cutoff_frequency_hz, slope_db_per_octave, DISPLAY_SAMPLE_RATE_HZ
    )
    _, complex_response = signal.sosfreqz(
        filter_sections, worN=frequencies_hz, fs=DISPLAY_SAMPLE_RATE_HZ
    )
    magnitudes_db = 20.0 * np.log10(np.maximum(np.abs(complex_response), 1e-12))
    return frequencies_hz, magnitudes_db
