"""Catppuccin UI themes.

Colors follow the official Catppuccin palette:
https://github.com/catppuccin/catppuccin (MIT license, (c) 2021 Catppuccin)
"""

from thonny import get_workbench
from thonny.plugins.flat_ui_themes import flat

MOCHA = dict(
    frame_background="#181825",  # mantle
    text_background="#1e1e2e",  # base
    normal_detail="#313244",  # surface0
    high_detail="#45475a",  # surface1
    low_detail="#313244",  # surface0
    scrollbar_background="#45475a",  # surface1
    trough_background="#181825",  # mantle
    active_tab_background="#1e1e2e",  # base
    normal_foreground="#cdd6f4",  # text
    high_foreground="#ffffff",
    low_foreground="#6c7086",  # overlay0
    link_foreground="#89b4fa",  # blue
    tip_background="#45475a",  # surface1
    tip_foreground="#cdd6f4",  # text
)

LATTE = dict(
    frame_background="#dce0e8",  # crust
    text_background="#eff1f5",  # base
    normal_detail="#ccd0da",  # surface0
    high_detail="#bcc0cc",  # surface1
    low_detail="#ccd0da",  # surface0
    scrollbar_background="#bcc0cc",  # surface1
    trough_background="#dce0e8",  # crust
    active_tab_background="#eff1f5",  # base
    normal_foreground="#4c4f69",  # text
    high_foreground="#000000",
    low_foreground="#9ca0b0",  # overlay0
    link_foreground="#1e66f5",  # blue
    tip_background="#bcc0cc",  # surface1
    tip_foreground="#4c4f69",  # text
    custom_menubar=0,
)


def load_plugin() -> None:
    wb = get_workbench()
    dark_images = {"tab-close-active": "tab-close-active-dark"}

    wb.add_ui_theme("Catppuccin Mocha", "Clean Dark", flat(**MOCHA), images=dark_images)
    wb.add_ui_theme("Catppuccin Latte", "Enhanced Clam", flat(**LATTE))

    wb.add_look("Catppuccin Mocha", "Catppuccin Mocha", "Catppuccin Mocha")
    wb.add_look("Catppuccin Latte", "Catppuccin Latte", "Catppuccin Latte")
