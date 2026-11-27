# Mic Tuner

Offline-Software zum Einstellen eines (XLR-)Mikrofons mit **einstellbarem Hochpassfilter**
(Low Cut). Damit verschwinden tieffrequente Störgeräusche wie Brummen, Trittschall,
Tisch-Klopfen oder Lüfterrumpeln.

- ✅ Keine Internetverbindung: es wird kein Netzwerkmodul verwendet (per Test geprüft)
- ✅ Keine KI-Anbindung, keine Telemetrie, keine Update-Prüfung
- ✅ Einstellungen werden nur lokal gespeichert: `~/.mic_tuner/settings.json`

## Funktionen

| Regler | Beschreibung |
|---|---|
| **Hochpass aktiv** | Filter ein/aus (zum direkten A/B-Vergleich) |
| **Grenzfrequenz** | 20–400 Hz. Darunter wird abgeschwächt |
| **Flankensteilheit** | 12 / 24 / 36 dB pro Oktave: je höher, desto schärfer der Schnitt |
| **Verstärkung** | −20 … +30 dB, mit Übersteuerungsschutz |
| **Pegelanzeige** | Spitzenpegel in dBFS |
| **Frequenzkurve** | zeigt live, welche Frequenzen wie stark gedämpft werden |

**Empfehlung:** Mit 80 Hz / 12 dB/Okt anfangen. Ist der Bass immer noch zu hören,
die Frequenz langsam erhöhen (100–150 Hz) oder 24 dB/Okt wählen. Bei Sprache sind bis
etwa 150 Hz meist unproblematisch; darüber klingt die Stimme dünner.

## Signalweg

```
XLR-Mikrofon → Audio-Interface → Mic Tuner (Verstärkung → Hochpass) → Ausgabegerät
```

Ein XLR-Mikrofon hängt immer an einem Audio-Interface oder Mixer. Dieses wählst du als
**Eingang** aus. Als **Ausgang** gibt es zwei sinnvolle Möglichkeiten:

1. **Kopfhörer**: zum Anhören und Einstellen.
2. **Virtuelles Audiokabel** (z. B. *VB-Audio Virtual Cable* unter Windows oder
   *BlackHole* unter macOS): Damit bekommen Discord, OBS, Zoom usw. das gefilterte
   Signal. In diesen Programmen wählst du dann den Ausgang des virtuellen Kabels als
   Mikrofon aus.

> Hinweis für Windows: Ein- und Ausgang sollten denselben Treibertyp haben
> (der Typ steht in Klammern hinter dem Gerätenamen, z. B. beide „Windows WASAPI").

## Installation

Voraussetzung: Python 3.10 oder neuer, mit tkinter (bei der Windows- und
macOS-Installation von python.org ist es dabei).

```bash
pip install -r requirements.txt
```

Die Installation der Pakete braucht einmalig Internet, die Software selbst danach nicht mehr.
Unter Linux zusätzlich: `sudo apt install python3-tk libportaudio2`.

## Starten

**Windows:** Doppelklick auf `start.bat`. Beim ersten Start wird automatisch eine
lokale Python-Umgebung (`.venv`) eingerichtet. Dafür braucht es einmalig Internet.
Danach startet das Programm direkt. Es muss nur Python installiert sein.

Manuell:

```bash
python -m mic_tuner
```

## Entwicklung

Die Coding-Guidelines stehen in [GUIDELINES.md](GUIDELINES.md). Tests ausführen:

```bash
pip install -r requirements-dev.txt
python -m pytest
```

`tests/test_code_guidelines.py` prüft automatisch:
kein „and" in Funktionsnamen, maximal 30 Zeilen pro Funktion, keine Netzwerk- oder KI-Module.

## Projektstruktur

```
mic_tuner/
  high_pass_filter.py    Butterworth-Hochpass, blockweise und thread-sicher
  signal_level.py        Verstärkung, Übersteuerungsschutz, Pegelmessung
  audio_engine.py        Echtzeit-Audiostream (Eingang → Filter → Ausgang)
  device_catalog.py      Auflistung der lokalen Audiogeräte
  frequency_response.py  Berechnung der Filterkurve für die Anzeige
  settings_store.py      Lokale Einstellungen (JSON)
  gui/                   tkinter-Oberfläche (deutsche Texte in ui_texts.py)
tests/                   Unit-Tests und Guideline-Prüfungen
```
