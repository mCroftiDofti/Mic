"""Tests for gain, clipping protection and level measurement."""

import numpy as np
import pytest

from mic_tuner.signal_level import (
    SILENCE_FLOOR_DB,
    apply_gain,
    calculate_peak_decibels,
    limit_to_full_scale,
)


def test_six_decibels_doubles_the_amplitude():
    amplified_samples = apply_gain(np.array([0.25]), 6.0206)
    assert amplified_samples[0] == pytest.approx(0.5, rel=1e-3)


def test_samples_are_limited_to_full_scale():
    np.testing.assert_array_equal(limit_to_full_scale(np.array([-3.0, 0.2, 2.0])), [-1.0, 0.2, 1.0])


def test_full_scale_peak_is_zero_decibels():
    assert calculate_peak_decibels(np.array([0.0, -1.0, 0.5])) == pytest.approx(0.0)


def test_silence_returns_silence_floor():
    assert calculate_peak_decibels(np.zeros(64)) == SILENCE_FLOOR_DB
    assert calculate_peak_decibels(np.array([])) == SILENCE_FLOOR_DB
