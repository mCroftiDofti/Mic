"""Adjustable Butterworth high-pass filter that removes low-frequency rumble."""

import threading

import numpy as np
from scipy import signal

MINIMUM_CUTOFF_FREQUENCY_HZ = 20.0
MAXIMUM_CUTOFF_FREQUENCY_HZ = 400.0

# Every filter order adds 6 dB per octave of attenuation below the cutoff.
FILTER_ORDER_BY_SLOPE_DB_PER_OCTAVE = {12: 2, 24: 4, 36: 6}


def design_high_pass_sections(cutoff_frequency_hz, slope_db_per_octave, sample_rate_hz):
    """Return second-order sections (SOS) of a Butterworth high-pass filter."""
    filter_order = FILTER_ORDER_BY_SLOPE_DB_PER_OCTAVE[slope_db_per_octave]
    return signal.butter(
        filter_order,
        cutoff_frequency_hz,
        btype="highpass",
        fs=sample_rate_hz,
        output="sos",
    )


def clamp_cutoff_frequency(cutoff_frequency_hz):
    """Keep the cutoff frequency inside the supported range."""
    return min(max(cutoff_frequency_hz, MINIMUM_CUTOFF_FREQUENCY_HZ), MAXIMUM_CUTOFF_FREQUENCY_HZ)


class HighPassFilter:
    """Stateful high-pass filter for continuous block-wise audio processing.

    Parameter setters may be called from the GUI thread while
    `process_block` runs in the audio thread, so access is guarded by a lock.
    """

    def __init__(self, sample_rate_hz, cutoff_frequency_hz=80.0, slope_db_per_octave=12):
        self._sample_rate_hz = sample_rate_hz
        self._cutoff_frequency_hz = clamp_cutoff_frequency(cutoff_frequency_hz)
        self._slope_db_per_octave = slope_db_per_octave
        self._is_enabled = True
        self._parameter_lock = threading.Lock()
        self._filter_sections = self._create_filter_sections()
        self._filter_state = self._create_silent_filter_state()

    @property
    def cutoff_frequency_hz(self):
        return self._cutoff_frequency_hz

    @property
    def slope_db_per_octave(self):
        return self._slope_db_per_octave

    @property
    def is_enabled(self):
        return self._is_enabled

    def set_cutoff_frequency(self, cutoff_frequency_hz):
        """Change the cutoff frequency while keeping the running filter state."""
        self._cutoff_frequency_hz = clamp_cutoff_frequency(cutoff_frequency_hz)
        new_filter_sections = self._create_filter_sections()
        with self._parameter_lock:
            self._filter_sections = new_filter_sections

    def set_slope(self, slope_db_per_octave):
        """Change the steepness; the filter state is reset because its shape changes."""
        if slope_db_per_octave not in FILTER_ORDER_BY_SLOPE_DB_PER_OCTAVE:
            raise ValueError(f"Unsupported slope: {slope_db_per_octave} dB/octave")
        self._slope_db_per_octave = slope_db_per_octave
        new_filter_sections = self._create_filter_sections()
        with self._parameter_lock:
            self._filter_sections = new_filter_sections
            self._filter_state = self._create_silent_filter_state()

    def set_enabled(self, is_enabled):
        """Switch the filter on or off (bypass)."""
        with self._parameter_lock:
            if is_enabled and not self._is_enabled:
                self._filter_state = self._create_silent_filter_state()
            self._is_enabled = is_enabled

    def process_block(self, input_samples):
        """Filter one block of mono samples and return the filtered block."""
        with self._parameter_lock:
            if not self._is_enabled:
                return np.asarray(input_samples, dtype=np.float64)
            filtered_samples, self._filter_state = signal.sosfilt(
                self._filter_sections, input_samples, zi=self._filter_state
            )
        return filtered_samples

    def _create_filter_sections(self):
        return design_high_pass_sections(
            self._cutoff_frequency_hz, self._slope_db_per_octave, self._sample_rate_hz
        )

    def _create_silent_filter_state(self):
        section_count = self._filter_sections.shape[0]
        return np.zeros((section_count, 2))
