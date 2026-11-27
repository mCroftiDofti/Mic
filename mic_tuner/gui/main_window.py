"""Main window: device selection, high-pass controls, gain, level meter."""

import tkinter
from tkinter import messagebox, ttk

from mic_tuner.audio_engine import AudioEngine
from mic_tuner.device_catalog import (
    filter_devices_by_host_api,
    find_default_output_device,
    find_device_by_display_name,
    list_input_devices,
    list_output_devices,
)
from mic_tuner.gui import ui_texts
from mic_tuner.gui.response_canvas import ResponseCanvas
from mic_tuner.high_pass_filter import (
    FILTER_ORDER_BY_SLOPE_DB_PER_OCTAVE,
    MAXIMUM_CUTOFF_FREQUENCY_HZ,
    MINIMUM_CUTOFF_FREQUENCY_HZ,
)
from mic_tuner.settings_store import load_settings, save_settings
from mic_tuner.signal_level import SILENCE_FLOOR_DB

LEVEL_METER_REFRESH_INTERVAL_MS = 50
MINIMUM_INPUT_GAIN_DB = -20.0
MAXIMUM_INPUT_GAIN_DB = 30.0
SECTION_PADDING = {"padx": 10, "pady": 6}


class MainWindow:
    """Connects the tkinter widgets with the audio engine."""

    def __init__(self, root_window):
        self._root_window = root_window
        self._settings = load_settings()
        self._audio_engine = AudioEngine(self._settings)
        self._input_devices = list_input_devices()
        self._output_devices = list_output_devices()
        self._create_tk_variables()
        self._build_layout()
        self._redraw_response_curve()
        self._schedule_level_meter_refresh()
        root_window.protocol("WM_DELETE_WINDOW", self._close_window)

    # ---------------------------------------------------------------- setup

    def _create_tk_variables(self):
        self._selected_input_name = tkinter.StringVar(value=self._settings.input_device_name)
        self._selected_output_name = tkinter.StringVar(value=self._settings.output_device_name)
        self._cutoff_frequency_hz = tkinter.DoubleVar(value=self._settings.cutoff_frequency_hz)
        self._slope_db_per_octave = tkinter.IntVar(value=self._settings.slope_db_per_octave)
        self._is_filter_enabled = tkinter.BooleanVar(value=self._settings.is_filter_enabled)
        self._input_gain_db = tkinter.DoubleVar(value=self._settings.input_gain_db)
        self._status_text = tkinter.StringVar(value=ui_texts.STATUS_STOPPED)
        self._peak_level_text = tkinter.StringVar(value=ui_texts.PEAK_LEVEL_SILENT)

    def _build_layout(self):
        self._root_window.title(ui_texts.WINDOW_TITLE)
        self._root_window.resizable(False, False)
        self._build_device_section()
        self._build_filter_section()
        self._build_gain_section()
        self._build_control_section()

    def _build_device_section(self):
        device_frame = ttk.LabelFrame(self._root_window, text=ui_texts.DEVICE_SECTION_TITLE)
        device_frame.pack(fill="x", **SECTION_PADDING)
        ttk.Label(device_frame, text=ui_texts.INPUT_DEVICE_LABEL).grid(row=0, column=0, sticky="w")
        self._input_device_box = self._create_device_box(device_frame, self._selected_input_name)
        self._input_device_box.grid(row=0, column=1, sticky="ew", pady=2)
        self._input_device_box.bind("<<ComboboxSelected>>", self._show_matching_output_devices)
        ttk.Label(device_frame, text=ui_texts.OUTPUT_DEVICE_LABEL).grid(row=1, column=0, sticky="w")
        self._output_device_box = self._create_device_box(device_frame, self._selected_output_name)
        self._output_device_box.grid(row=1, column=1, sticky="ew", pady=2)
        ttk.Button(
            device_frame, text=ui_texts.REFRESH_DEVICES_BUTTON, command=self._reload_device_lists
        ).grid(row=2, column=1, sticky="e", pady=2)
        self._fill_device_boxes()

    def _create_device_box(self, parent_frame, selected_name_variable):
        return ttk.Combobox(
            parent_frame, textvariable=selected_name_variable, state="readonly", width=48
        )

    def _build_filter_section(self):
        filter_frame = ttk.LabelFrame(self._root_window, text=ui_texts.FILTER_SECTION_TITLE)
        filter_frame.pack(fill="x", **SECTION_PADDING)
        ttk.Checkbutton(
            filter_frame, text=ui_texts.FILTER_ENABLED_CHECKBOX,
            variable=self._is_filter_enabled, command=self._apply_filter_enabled,
        ).pack(anchor="w")
        self._build_cutoff_slider(filter_frame)
        self._build_slope_selector(filter_frame)
        ttk.Label(filter_frame, text=ui_texts.CUTOFF_HINT, foreground="#666666").pack(anchor="w")
        self._response_canvas = ResponseCanvas(filter_frame)
        self._response_canvas.pack(pady=4)

    def _build_cutoff_slider(self, parent_frame):
        ttk.Label(parent_frame, text=ui_texts.CUTOFF_FREQUENCY_LABEL).pack(anchor="w")
        tkinter.Scale(
            parent_frame, variable=self._cutoff_frequency_hz, orient="horizontal",
            from_=MINIMUM_CUTOFF_FREQUENCY_HZ, to=MAXIMUM_CUTOFF_FREQUENCY_HZ,
            resolution=1, length=420, command=self._apply_cutoff_frequency,
        ).pack(anchor="w")

    def _build_slope_selector(self, parent_frame):
        slope_frame = ttk.Frame(parent_frame)
        slope_frame.pack(anchor="w", pady=2)
        ttk.Label(slope_frame, text=ui_texts.SLOPE_LABEL).pack(side="left")
        for slope_option_db in FILTER_ORDER_BY_SLOPE_DB_PER_OCTAVE:
            ttk.Radiobutton(
                slope_frame, text=ui_texts.SLOPE_OPTION_TEMPLATE.format(slope_option_db),
                value=slope_option_db, variable=self._slope_db_per_octave,
                command=self._apply_slope,
            ).pack(side="left", padx=4)

    def _build_gain_section(self):
        gain_frame = ttk.LabelFrame(self._root_window, text=ui_texts.GAIN_SECTION_TITLE)
        gain_frame.pack(fill="x", **SECTION_PADDING)
        ttk.Label(gain_frame, text=ui_texts.INPUT_GAIN_LABEL).pack(anchor="w")
        tkinter.Scale(
            gain_frame, variable=self._input_gain_db, orient="horizontal",
            from_=MINIMUM_INPUT_GAIN_DB, to=MAXIMUM_INPUT_GAIN_DB,
            resolution=0.5, length=420, command=self._apply_input_gain,
        ).pack(anchor="w")
        self._level_meter_bar = ttk.Progressbar(
            gain_frame, maximum=-SILENCE_FLOOR_DB, length=420, mode="determinate"
        )
        self._level_meter_bar.pack(anchor="w", pady=2)
        ttk.Label(gain_frame, textvariable=self._peak_level_text).pack(anchor="w")

    def _build_control_section(self):
        control_frame = ttk.Frame(self._root_window)
        control_frame.pack(fill="x", **SECTION_PADDING)
        self._start_stop_button = ttk.Button(
            control_frame, text=ui_texts.START_BUTTON, command=self._toggle_audio_stream
        )
        self._start_stop_button.pack(side="left")
        ttk.Label(control_frame, textvariable=self._status_text).pack(side="left", padx=10)

    # -------------------------------------------------------------- devices

    def _fill_device_boxes(self):
        self._input_device_box["values"] = [device.display_name for device in self._input_devices]
        self._show_matching_output_devices()

    def _show_matching_output_devices(self, _selection_event=None):
        """Offer only outputs with the driver type of the chosen input (Windows cannot mix them)."""
        matching_output_devices = self._list_matching_output_devices()
        self._output_device_box["values"] = [device.display_name for device in matching_output_devices]
        selected_output = find_device_by_display_name(
            matching_output_devices, self._selected_output_name.get()
        )
        if selected_output is None:
            self._preselect_default_output(matching_output_devices)

    def _list_matching_output_devices(self):
        selected_input = find_device_by_display_name(self._input_devices, self._selected_input_name.get())
        if selected_input is None:
            return self._output_devices
        return filter_devices_by_host_api(self._output_devices, selected_input.host_api_name)

    def _preselect_default_output(self, matching_output_devices):
        default_output = find_default_output_device(matching_output_devices)
        self._selected_output_name.set(default_output.display_name if default_output else "")

    def _reload_device_lists(self):
        self._input_devices = list_input_devices()
        self._output_devices = list_output_devices()
        self._fill_device_boxes()

    def _find_selected_devices(self):
        """Return (input_device, output_device); an entry is None if nothing valid is chosen."""
        input_device = find_device_by_display_name(self._input_devices, self._selected_input_name.get())
        output_device = find_device_by_display_name(self._output_devices, self._selected_output_name.get())
        return input_device, output_device

    # ------------------------------------------------------- start / stop

    def _toggle_audio_stream(self):
        if self._audio_engine.is_running:
            self._stop_audio_stream()
        else:
            self._start_audio_stream()

    def _start_audio_stream(self):
        input_device, output_device = self._find_selected_devices()
        if input_device is None or output_device is None:
            messagebox.showerror(ui_texts.ERROR_TITLE, ui_texts.ERROR_NO_DEVICE_SELECTED)
            return
        try:
            self._audio_engine.start(input_device, output_device)
        except Exception as stream_error:  # PortAudio raises various error types
            messagebox.showerror(ui_texts.ERROR_TITLE, ui_texts.ERROR_STREAM_FAILED.format(stream_error))
            return
        self._remember_selected_devices()
        self._show_running_state()

    def _stop_audio_stream(self):
        self._audio_engine.stop()
        self._show_stopped_state()
        save_settings(self._settings)

    def _show_running_state(self):
        self._start_stop_button.configure(text=ui_texts.STOP_BUTTON)
        self._status_text.set(ui_texts.STATUS_RUNNING)

    def _show_stopped_state(self):
        self._start_stop_button.configure(text=ui_texts.START_BUTTON)
        self._status_text.set(ui_texts.STATUS_STOPPED)

    def _remember_selected_devices(self):
        self._settings.input_device_name = self._selected_input_name.get()
        self._settings.output_device_name = self._selected_output_name.get()
        save_settings(self._settings)

    # ------------------------------------------------------ control events

    def _apply_cutoff_frequency(self, _slider_text=None):
        self._audio_engine.update_cutoff_frequency(self._cutoff_frequency_hz.get())
        self._redraw_response_curve()

    def _apply_slope(self):
        self._audio_engine.update_slope(self._slope_db_per_octave.get())
        self._redraw_response_curve()

    def _apply_filter_enabled(self):
        self._audio_engine.update_filter_enabled(self._is_filter_enabled.get())
        self._redraw_response_curve()

    def _apply_input_gain(self, _slider_text=None):
        self._audio_engine.update_input_gain(self._input_gain_db.get())

    def _redraw_response_curve(self):
        self._response_canvas.draw_response(
            self._cutoff_frequency_hz.get(),
            self._slope_db_per_octave.get(),
            self._is_filter_enabled.get(),
        )

    # --------------------------------------------------------- level meter

    def _schedule_level_meter_refresh(self):
        self._root_window.after(LEVEL_METER_REFRESH_INTERVAL_MS, self._refresh_level_meter)

    def _refresh_level_meter(self):
        peak_level_db = self._audio_engine.peak_level_db
        self._level_meter_bar["value"] = peak_level_db - SILENCE_FLOOR_DB
        if self._audio_engine.is_running:
            self._peak_level_text.set(ui_texts.PEAK_LEVEL_TEMPLATE.format(peak_level_db))
        else:
            self._peak_level_text.set(ui_texts.PEAK_LEVEL_SILENT)
        self._schedule_level_meter_refresh()

    # ------------------------------------------------------------- closing

    def _close_window(self):
        self._audio_engine.stop()
        save_settings(self._settings)
        self._root_window.destroy()
