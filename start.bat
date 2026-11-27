@echo off
rem ---------------------------------------------------------------------------
rem Starts Mic Tuner on Windows (double-click this file).
rem On the first run a local Python environment (.venv) is created and the
rem required packages are installed. This needs internet only once.
rem ---------------------------------------------------------------------------
setlocal
cd /d "%~dp0"

set "VENV_PYTHON=.venv\Scripts\python.exe"
set "SETUP_DONE_MARKER=.venv\setup_done.txt"

rem Prefer the official Python launcher "py", fall back to "python".
set "SYSTEM_PYTHON="
where py >nul 2>nul && set "SYSTEM_PYTHON=py -3"
if not defined SYSTEM_PYTHON (
    where python >nul 2>nul && set "SYSTEM_PYTHON=python"
)
if not defined SYSTEM_PYTHON goto :python_missing

if not exist "%SETUP_DONE_MARKER%" call :create_environment || goto :setup_failed

echo Mic Tuner wird gestartet ...
"%VENV_PYTHON%" -m mic_tuner
if errorlevel 1 (
    echo.
    echo Mic Tuner wurde mit einem Fehler beendet.
    pause
)
exit /b 0

rem ---------------------------------------------------------------------------
:create_environment
echo Erster Start: Python-Umgebung wird eingerichtet, bitte warten ...
if exist ".venv" rmdir /s /q ".venv"
%SYSTEM_PYTHON% -m venv .venv || exit /b 1
"%VENV_PYTHON%" -m pip install --upgrade pip || exit /b 1
"%VENV_PYTHON%" -m pip install -r requirements.txt || exit /b 1
echo done> "%SETUP_DONE_MARKER%"
echo Einrichtung abgeschlossen.
exit /b 0

rem ---------------------------------------------------------------------------
:python_missing
echo Python wurde nicht gefunden.
echo Bitte Python von https://www.python.org/downloads/ installieren
echo und dabei den Haken bei "Add python.exe to PATH" setzen.
pause
exit /b 1

:setup_failed
echo.
echo Die Einrichtung ist fehlgeschlagen. Bitte Internetverbindung pruefen
echo und start.bat erneut ausfuehren.
pause
exit /b 1
