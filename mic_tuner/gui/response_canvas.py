"""Canvas widget that draws the frequency response of the high-pass filter."""

import math
import tkinter

from mic_tuner.frequency_response import (
    HIGHEST_DISPLAY_FREQUENCY_HZ,
    LOWEST_DISPLAY_FREQUENCY_HZ,
    calculate_response_curve,
)

CANVAS_WIDTH_PX = 420
CANVAS_HEIGHT_PX = 150
PLOT_MARGIN_PX = 28
LOWEST_DISPLAY_LEVEL_DB = -48.0
HIGHEST_DISPLAY_LEVEL_DB = 6.0
GRID_FREQUENCIES_HZ = (50, 100, 200, 500, 1000, 2000, 5000, 10000)
GRID_LEVELS_DB = (0, -12, -24, -36)
CURVE_COLOR = "#1f77b4"
BYPASSED_CURVE_COLOR = "#a0a0a0"
GRID_COLOR = "#dddddd"
LABEL_COLOR = "#666666"


class ResponseCanvas(tkinter.Canvas):
    """Shows how strongly each frequency is attenuated by the current filter."""

    def __init__(self, parent_widget):
        super().__init__(
            parent_widget, width=CANVAS_WIDTH_PX, height=CANVAS_HEIGHT_PX, background="white"
        )

    def draw_response(self, cutoff_frequency_hz, slope_db_per_octave, is_filter_enabled):
        """Redraw grid plus filter curve for the given parameters."""
        self.delete("all")
        self._draw_frequency_grid()
        self._draw_level_grid()
        frequencies_hz, magnitudes_db = calculate_response_curve(
            cutoff_frequency_hz, slope_db_per_octave
        )
        curve_color = CURVE_COLOR if is_filter_enabled else BYPASSED_CURVE_COLOR
        self._draw_curve(frequencies_hz, magnitudes_db, curve_color)

    def _draw_frequency_grid(self):
        for grid_frequency_hz in GRID_FREQUENCIES_HZ:
            x_position = self._convert_frequency_to_x(grid_frequency_hz)
            self.create_line(x_position, PLOT_MARGIN_PX, x_position, self._plot_bottom(), fill=GRID_COLOR)
            self.create_text(
                x_position, self._plot_bottom() + 10,
                text=format_frequency_label(grid_frequency_hz), fill=LABEL_COLOR, font=("", 7),
            )

    def _draw_level_grid(self):
        for grid_level_db in GRID_LEVELS_DB:
            y_position = self._convert_level_to_y(grid_level_db)
            self.create_line(PLOT_MARGIN_PX, y_position, self._plot_right(), y_position, fill=GRID_COLOR)
            self.create_text(
                PLOT_MARGIN_PX - 4, y_position,
                text=str(grid_level_db), anchor="e", fill=LABEL_COLOR, font=("", 7),
            )

    def _draw_curve(self, frequencies_hz, magnitudes_db, curve_color):
        curve_points = []
        for frequency_hz, magnitude_db in zip(frequencies_hz, magnitudes_db):
            curve_points.append(self._convert_frequency_to_x(frequency_hz))
            curve_points.append(self._convert_level_to_y(magnitude_db))
        self.create_line(*curve_points, fill=curve_color, width=2, smooth=True)

    def _convert_frequency_to_x(self, frequency_hz):
        """Map a frequency onto the logarithmic horizontal axis."""
        lowest_log = math.log10(LOWEST_DISPLAY_FREQUENCY_HZ)
        highest_log = math.log10(HIGHEST_DISPLAY_FREQUENCY_HZ)
        relative_position = (math.log10(frequency_hz) - lowest_log) / (highest_log - lowest_log)
        return PLOT_MARGIN_PX + relative_position * (self._plot_right() - PLOT_MARGIN_PX)

    def _convert_level_to_y(self, level_db):
        """Map a level in dB onto the vertical axis, clamped to the visible range."""
        visible_level_db = min(max(level_db, LOWEST_DISPLAY_LEVEL_DB), HIGHEST_DISPLAY_LEVEL_DB)
        relative_position = (HIGHEST_DISPLAY_LEVEL_DB - visible_level_db) / (
            HIGHEST_DISPLAY_LEVEL_DB - LOWEST_DISPLAY_LEVEL_DB
        )
        return PLOT_MARGIN_PX + relative_position * (self._plot_bottom() - PLOT_MARGIN_PX)

    def _plot_right(self):
        return CANVAS_WIDTH_PX - 10

    def _plot_bottom(self):
        return CANVAS_HEIGHT_PX - 20


def format_frequency_label(frequency_hz):
    """Format 1000 as '1k', 200 as '200'."""
    if frequency_hz >= 1000:
        return f"{frequency_hz // 1000}k"
    return str(frequency_hz)
