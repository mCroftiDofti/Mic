"""Loads and saves user settings as a local JSON file (no cloud, no network)."""

import json
from dataclasses import asdict, dataclass, fields
from pathlib import Path

DEFAULT_SETTINGS_FILE = Path.home() / ".mic_tuner" / "settings.json"


@dataclass
class MicSettings:
    input_device_name: str = ""
    output_device_name: str = ""
    cutoff_frequency_hz: float = 80.0
    slope_db_per_octave: int = 12
    is_filter_enabled: bool = True
    input_gain_db: float = 0.0


def load_settings(settings_file=DEFAULT_SETTINGS_FILE):
    """Read settings from disk; fall back to defaults if the file is missing or broken."""
    try:
        stored_values = json.loads(Path(settings_file).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return MicSettings()
    return create_settings_from_dict(stored_values)


def create_settings_from_dict(stored_values):
    """Build settings from a dict, ignoring unknown keys from older or newer versions."""
    known_field_names = {settings_field.name for settings_field in fields(MicSettings)}
    known_values = {
        key: value for key, value in stored_values.items() if key in known_field_names
    }
    return MicSettings(**known_values)


def save_settings(settings, settings_file=DEFAULT_SETTINGS_FILE):
    """Write settings to disk as readable JSON."""
    settings_path = Path(settings_file)
    settings_path.parent.mkdir(parents=True, exist_ok=True)
    settings_path.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
