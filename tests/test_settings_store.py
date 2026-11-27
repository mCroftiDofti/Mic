"""Tests for storing settings in a local JSON file."""

from mic_tuner.settings_store import MicSettings, load_settings, save_settings


def test_saved_settings_are_loaded_again(tmp_path):
    settings_file = tmp_path / "settings.json"
    original_settings = MicSettings(input_device_name="Focusrite", cutoff_frequency_hz=110.0)
    save_settings(original_settings, settings_file)
    assert load_settings(settings_file) == original_settings


def test_missing_file_returns_default_settings(tmp_path):
    assert load_settings(tmp_path / "missing.json") == MicSettings()


def test_broken_file_returns_default_settings(tmp_path):
    settings_file = tmp_path / "settings.json"
    settings_file.write_text("{ not json", encoding="utf-8")
    assert load_settings(settings_file) == MicSettings()


def test_unknown_keys_are_ignored(tmp_path):
    settings_file = tmp_path / "settings.json"
    settings_file.write_text('{"cutoff_frequency_hz": 90, "unknown_key": 1}', encoding="utf-8")
    assert load_settings(settings_file).cutoff_frequency_hz == 90
