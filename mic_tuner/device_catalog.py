"""Lists the local audio devices (e.g. the audio interface of the XLR microphone)."""

from dataclasses import dataclass

import sounddevice


@dataclass(frozen=True)
class AudioDevice:
    index: int
    display_name: str
    host_api_name: str
    default_sample_rate_hz: float
    max_input_channels: int
    max_output_channels: int


def list_all_devices():
    """Return every audio device known to the operating system."""
    host_api_names = [host_api["name"] for host_api in sounddevice.query_hostapis()]
    return [
        convert_to_audio_device(device_index, device_info, host_api_names)
        for device_index, device_info in enumerate(sounddevice.query_devices())
    ]


def find_default_output_indices():
    """Return the index of the default output device of every driver type (host API)."""
    return {host_api["default_output_device"] for host_api in sounddevice.query_hostapis()}


def convert_to_audio_device(device_index, device_info, host_api_names):
    """Wrap the raw sounddevice info; the host API is added because Windows lists
    the same hardware once per driver type (MME, WASAPI, ...)."""
    host_api_name = host_api_names[device_info["hostapi"]]
    return AudioDevice(
        index=device_index,
        display_name=f"{device_info['name']} ({host_api_name})",
        host_api_name=host_api_name,
        default_sample_rate_hz=float(device_info["default_samplerate"]),
        max_input_channels=int(device_info["max_input_channels"]),
        max_output_channels=int(device_info["max_output_channels"]),
    )


def list_input_devices():
    """Return all devices that can record audio."""
    return [device for device in list_all_devices() if device.max_input_channels > 0]


def list_output_devices():
    """Return all devices that can play audio."""
    return [device for device in list_all_devices() if device.max_output_channels > 0]


def filter_devices_by_host_api(devices, host_api_name):
    """Return only devices of one driver type; Windows cannot mix driver types in one stream."""
    return [device for device in devices if device.host_api_name == host_api_name]


def find_default_output_device(output_devices):
    """Return the system default output among the given devices, else the first one."""
    default_output_indices = find_default_output_indices()
    for output_device in output_devices:
        if output_device.index in default_output_indices:
            return output_device
    return output_devices[0] if output_devices else None


def find_device_by_display_name(devices, display_name):
    """Return the device with the given display name, or None if it is not connected."""
    for device in devices:
        if device.display_name == display_name:
            return device
    return None
