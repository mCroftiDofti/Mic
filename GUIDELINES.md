# Coding Guidelines

These rules apply to every contribution to this project.
Readability always comes first.

## Language

- All code is written in **English** (identifiers, modules, classes).
- All comments and docstrings are written in **English**.
- All commit messages are written in **English**.
- Only user-facing UI texts may be German; they live in `mic_tuner/gui/ui_texts.py`.

## Method names

- Method and function names must be **unambiguous** and should already
  describe what happens inside (e.g. `calculate_peak_decibels`, not `calc`).
- Method and function names must **not contain "and"**.
  If a name needs "and", the method does two things and must be split.

## Variable names

- Variable names must be **unambiguous** and describe what the value is used for
  (e.g. `cutoff_frequency_hz`, not `f` or `value`).
- Units belong in the name when they matter (`_hz`, `_db`, `_seconds`).

## Method size

- There must be **no large methods**. Split them into well-named helper functions.
- Guide value: a function body should not exceed **30 lines**.

## Privacy / offline

- The software must **never open a network connection**.
- No AI services, no telemetry, no update checks.
- Network modules (`socket`, `urllib`, `http`, `requests`, ...) must not be imported.

## Automatic checks

`tests/test_code_guidelines.py` verifies the rules that can be checked automatically
(no "and" in function names, function length, forbidden network imports).
Run all tests with:

```bash
python -m pytest
```
