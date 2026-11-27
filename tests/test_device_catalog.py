"""Tests for selecting compatible audio devices."""

import pytest

device_catalog = pytest.importorskip("mic_tuner.device_catalog", exc_type=OSError)
AudioDevice = device_catalog.AudioDevice

MME_HEADPHONES = AudioDevice(3, "Headphones (MME)", "MME", 44100.0, 0, 2)
WASAPI_HEADPHONES = AudioDevice(7, "Headphones (Windows WASAPI)", "Windows WASAPI", 48000.0, 0, 2)
WASAPI_SPEAKERS = AudioDevice(8, "Speakers (Windows WASAPI)", "Windows WASAPI", 48000.0, 0, 2)
ALL_OUTPUT_DEVICES = [MME_HEADPHONES, WASAPI_HEADPHONES, WASAPI_SPEAKERS]


def test_only_devices_of_the_same_driver_type_are_kept():
    matching_devices = device_catalog.filter_devices_by_host_api(ALL_OUTPUT_DEVICES, "Windows WASAPI")
    assert matching_devices == [WASAPI_HEADPHONES, WASAPI_SPEAKERS]


def test_system_default_output_is_preferred(monkeypatch):
    monkeypatch.setattr(device_catalog, "find_default_output_indices", lambda: {3, 8})
    wasapi_devices = [WASAPI_HEADPHONES, WASAPI_SPEAKERS]
    assert device_catalog.find_default_output_device(wasapi_devices) == WASAPI_SPEAKERS


def test_first_device_is_used_without_system_default(monkeypatch):
    monkeypatch.setattr(device_catalog, "find_default_output_indices", lambda: set())
    assert device_catalog.find_default_output_device(ALL_OUTPUT_DEVICES) == MME_HEADPHONES


def test_no_device_returns_none(monkeypatch):
    monkeypatch.setattr(device_catalog, "find_default_output_indices", lambda: set())
    assert device_catalog.find_default_output_device([]) is None
