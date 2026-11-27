"""All user-facing texts of the GUI (German), kept in one place."""

WINDOW_TITLE = "Mic Tuner – Mikrofon einstellen (offline)"

DEVICE_SECTION_TITLE = "Geräte"
INPUT_DEVICE_LABEL = "Eingang (Audio-Interface / XLR):"
OUTPUT_DEVICE_LABEL = "Ausgang (Kopfhörer / virtuelles Kabel):"
REFRESH_DEVICES_BUTTON = "Geräte neu laden"

FILTER_SECTION_TITLE = "Hochpass (Low Cut) gegen Bass-Geräusche"
FILTER_ENABLED_CHECKBOX = "Hochpass aktiv"
CUTOFF_FREQUENCY_LABEL = "Grenzfrequenz (Hz):"
SLOPE_LABEL = "Flankensteilheit:"
SLOPE_OPTION_TEMPLATE = "{} dB/Okt"
CUTOFF_HINT = "Tipp: Sprache meist 80–120 Hz, starkes Brummen/Trittschall 120–200 Hz."

GAIN_SECTION_TITLE = "Pegel"
INPUT_GAIN_LABEL = "Verstärkung (dB):"
PEAK_LEVEL_TEMPLATE = "Spitze: {:.1f} dBFS"
PEAK_LEVEL_SILENT = "Spitze: –"

START_BUTTON = "Start"
STOP_BUTTON = "Stopp"
STATUS_STOPPED = "Gestoppt"
STATUS_RUNNING = "Läuft – Signal wird gefiltert"

ERROR_TITLE = "Fehler"
ERROR_NO_DEVICE_SELECTED = "Bitte ein Eingangs- und ein Ausgangsgerät auswählen."
ERROR_STREAM_FAILED = (
    "Der Audio-Stream konnte nicht gestartet werden:\n\n{}\n\n"
    "Tipp: Ein- und Ausgang müssen denselben Treibertyp nutzen "
    "(Angabe in Klammern, z. B. beide 'MME' oder beide 'Windows WASAPI'). "
    "'MME' ist am kompatibelsten."
)
