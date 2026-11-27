"""Tests for the real-time processing of the audio engine (without real hardware)."""

import numpy as np
import pytest

pytest.importorskip("sounddevice", exc_type=OSError)

from mic_tuner.audio_engine import AudioEngine  # noqa: E402
from mic_tuner.settings_store import MicSettings  # noqa: E402

SAMPLE_RATE_HZ = 48000
BLOCK_SIZE_FRAMES = 256


def create_prepared_engine(settings):
    """Create an engine with a filter but without opening a hardware stream."""
    audio_engine = AudioEngine(settings)
    audio_engine._high_pass_filter = audio_engine._create_high_pass_filter(SAMPLE_RATE_HZ)
    return audio_engine


def run_audio_callback(audio_engine, input_samples, output_channel_count=2):
    output_block = np.zeros((len(input_samples), output_channel_count), dtype=np.float32)
    input_block = input_samples.reshape(-1, 1).astype(np.float32)
    audio_engine._process_audio_block(input_block, output_block, len(input_samples), None, None)
    return output_block


def test_mono_input_is_copied_to_every_output_channel():
    audio_engine = create_prepared_engine(MicSettings(is_filter_enabled=False))
    input_samples = np.linspace(-0.5, 0.5, BLOCK_SIZE_FRAMES)
    output_block = run_audio_callback(audio_engine, input_samples)
    np.testing.assert_allclose(output_block[:, 0], input_samples, atol=1e-6)
    np.testing.assert_allclose(output_block[:, 1], input_samples, atol=1e-6)


def test_gain_is_applied_with_clipping_protection():
    audio_engine = create_prepared_engine(MicSettings(is_filter_enabled=False, input_gain_db=20))
    output_block = run_audio_callback(audio_engine, np.full(BLOCK_SIZE_FRAMES, 0.5))
    assert np.max(output_block) == pytest.approx(1.0)


def test_constant_offset_is_removed_by_high_pass():
    audio_engine = create_prepared_engine(MicSettings(cutoff_frequency_hz=100))
    for _ in range(100):
        output_block = run_audio_callback(audio_engine, np.full(BLOCK_SIZE_FRAMES, 0.3))
    assert np.max(np.abs(output_block)) < 1e-3
