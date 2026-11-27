"""Tests for the high-pass filter."""

import numpy as np
import pytest

from mic_tuner.high_pass_filter import (
    MAXIMUM_CUTOFF_FREQUENCY_HZ,
    MINIMUM_CUTOFF_FREQUENCY_HZ,
    HighPassFilter,
)
from mic_tuner.signal_level import calculate_peak_decibels

SAMPLE_RATE_HZ = 48000
BLOCK_SIZE_FRAMES = 256


def generate_sine_wave(frequency_hz, duration_seconds=1.0):
    sample_times_seconds = np.arange(int(SAMPLE_RATE_HZ * duration_seconds)) / SAMPLE_RATE_HZ
    return 0.5 * np.sin(2 * np.pi * frequency_hz * sample_times_seconds)


def filter_in_blocks(high_pass_filter, input_samples):
    """Process the signal block by block, exactly like the audio callback does."""
    filtered_blocks = [
        high_pass_filter.process_block(input_samples[block_start:block_start + BLOCK_SIZE_FRAMES])
        for block_start in range(0, len(input_samples), BLOCK_SIZE_FRAMES)
    ]
    return np.concatenate(filtered_blocks)


def measure_attenuation_db(high_pass_filter, frequency_hz):
    input_samples = generate_sine_wave(frequency_hz)
    filtered_samples = filter_in_blocks(high_pass_filter, input_samples)
    settled_half = slice(len(input_samples) // 2, None)
    return calculate_peak_decibels(filtered_samples[settled_half]) - calculate_peak_decibels(
        input_samples[settled_half]
    )


def test_low_rumble_is_strongly_attenuated():
    high_pass_filter = HighPassFilter(SAMPLE_RATE_HZ, cutoff_frequency_hz=120, slope_db_per_octave=24)
    assert measure_attenuation_db(high_pass_filter, 30) < -40


def test_voice_frequencies_pass_unchanged():
    high_pass_filter = HighPassFilter(SAMPLE_RATE_HZ, cutoff_frequency_hz=120, slope_db_per_octave=24)
    assert measure_attenuation_db(high_pass_filter, 1000) == pytest.approx(0, abs=0.2)


def test_cutoff_frequency_is_attenuated_by_three_decibels():
    high_pass_filter = HighPassFilter(SAMPLE_RATE_HZ, cutoff_frequency_hz=100, slope_db_per_octave=12)
    assert measure_attenuation_db(high_pass_filter, 100) == pytest.approx(-3, abs=0.3)


def test_steeper_slope_attenuates_more():
    gentle_filter = HighPassFilter(SAMPLE_RATE_HZ, cutoff_frequency_hz=100, slope_db_per_octave=12)
    steep_filter = HighPassFilter(SAMPLE_RATE_HZ, cutoff_frequency_hz=100, slope_db_per_octave=36)
    assert measure_attenuation_db(steep_filter, 40) < measure_attenuation_db(gentle_filter, 40) - 20


def test_disabled_filter_passes_signal_unchanged():
    high_pass_filter = HighPassFilter(SAMPLE_RATE_HZ, cutoff_frequency_hz=200)
    high_pass_filter.set_enabled(False)
    input_samples = generate_sine_wave(30, duration_seconds=0.1)
    np.testing.assert_allclose(filter_in_blocks(high_pass_filter, input_samples), input_samples)


def test_cutoff_frequency_is_clamped_to_supported_range():
    high_pass_filter = HighPassFilter(SAMPLE_RATE_HZ)
    high_pass_filter.set_cutoff_frequency(1)
    assert high_pass_filter.cutoff_frequency_hz == MINIMUM_CUTOFF_FREQUENCY_HZ
    high_pass_filter.set_cutoff_frequency(5000)
    assert high_pass_filter.cutoff_frequency_hz == MAXIMUM_CUTOFF_FREQUENCY_HZ


def test_unsupported_slope_is_rejected():
    high_pass_filter = HighPassFilter(SAMPLE_RATE_HZ)
    with pytest.raises(ValueError):
        high_pass_filter.set_slope(18)
