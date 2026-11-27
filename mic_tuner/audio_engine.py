"""Real-time audio path: microphone -> gain -> high-pass filter -> output device."""

import sounddevice

from mic_tuner.high_pass_filter import HighPassFilter
from mic_tuner.signal_level import (
    SILENCE_FLOOR_DB,
    apply_gain,
    calculate_peak_decibels,
    limit_to_full_scale,
)

BLOCK_SIZE_FRAMES = 256
MAXIMUM_OUTPUT_CHANNELS = 2
WASAPI_HOST_API_NAME = "Windows WASAPI"


def create_driver_specific_settings(input_device):
    """WASAPI refuses differing sample rates of input/output unless auto-conversion is on."""
    if input_device.host_api_name != WASAPI_HOST_API_NAME:
        return None
    wasapi_settings = sounddevice.WasapiSettings(auto_convert=True)
    return (wasapi_settings, wasapi_settings)


class AudioEngine:
    """Owns the audio stream and applies the current settings to every block."""

    def __init__(self, settings):
        self._settings = settings
        self._audio_stream = None
        self._high_pass_filter = None
        self._peak_level_db = SILENCE_FLOOR_DB

    @property
    def is_running(self):
        return self._audio_stream is not None

    @property
    def peak_level_db(self):
        """Peak level of the most recent processed block in dBFS."""
        return self._peak_level_db if self.is_running else SILENCE_FLOOR_DB

    def start(self, input_device, output_device):
        """Open the audio stream between the chosen input and output device."""
        self.stop()
        sample_rate_hz = input_device.default_sample_rate_hz
        self._high_pass_filter = self._create_high_pass_filter(sample_rate_hz)
        audio_stream = self._open_audio_stream(input_device, output_device, sample_rate_hz)
        audio_stream.start()
        self._audio_stream = audio_stream

    def stop(self):
        """Close the audio stream if one is running."""
        if self._audio_stream is None:
            return
        self._audio_stream.stop()
        self._audio_stream.close()
        self._audio_stream = None

    def update_cutoff_frequency(self, cutoff_frequency_hz):
        self._settings.cutoff_frequency_hz = cutoff_frequency_hz
        if self._high_pass_filter is not None:
            self._high_pass_filter.set_cutoff_frequency(cutoff_frequency_hz)

    def update_slope(self, slope_db_per_octave):
        self._settings.slope_db_per_octave = slope_db_per_octave
        if self._high_pass_filter is not None:
            self._high_pass_filter.set_slope(slope_db_per_octave)

    def update_filter_enabled(self, is_filter_enabled):
        self._settings.is_filter_enabled = is_filter_enabled
        if self._high_pass_filter is not None:
            self._high_pass_filter.set_enabled(is_filter_enabled)

    def update_input_gain(self, input_gain_db):
        self._settings.input_gain_db = input_gain_db

    def _create_high_pass_filter(self, sample_rate_hz):
        high_pass_filter = HighPassFilter(
            sample_rate_hz,
            cutoff_frequency_hz=self._settings.cutoff_frequency_hz,
            slope_db_per_octave=self._settings.slope_db_per_octave,
        )
        high_pass_filter.set_enabled(self._settings.is_filter_enabled)
        return high_pass_filter

    def _open_audio_stream(self, input_device, output_device, sample_rate_hz):
        output_channel_count = min(MAXIMUM_OUTPUT_CHANNELS, output_device.max_output_channels)
        return sounddevice.Stream(
            device=(input_device.index, output_device.index),
            samplerate=sample_rate_hz,
            blocksize=BLOCK_SIZE_FRAMES,
            channels=(1, output_channel_count),
            dtype="float32",
            latency="low",
            extra_settings=create_driver_specific_settings(input_device),
            callback=self._process_audio_block,
        )

    def _process_audio_block(self, input_block, output_block, frame_count, time_info, status):
        """Audio callback: runs in the real-time audio thread for every block."""
        microphone_samples = input_block[:, 0]
        amplified_samples = apply_gain(microphone_samples, self._settings.input_gain_db)
        filtered_samples = self._high_pass_filter.process_block(amplified_samples)
        safe_samples = limit_to_full_scale(filtered_samples)
        self._peak_level_db = calculate_peak_decibels(safe_samples)
        # The mono microphone signal is copied to every output channel.
        output_block[:] = safe_samples.reshape(-1, 1)
