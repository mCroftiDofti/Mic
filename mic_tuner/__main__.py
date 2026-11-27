"""Entry point: `python -m mic_tuner`."""

import tkinter

from mic_tuner.gui.main_window import MainWindow


def run_application():
    root_window = tkinter.Tk()
    MainWindow(root_window)
    root_window.mainloop()


if __name__ == "__main__":
    run_application()
