"""Dracula and Alucard UI themes.

Dracula colors follow the official Dracula specification:
https://spec.draculatheme.com (MIT license, (c) 2023 Dracula Theme)

Alucard is the officially published light palette of the Dracula family:
https://github.com/dracula/dracula-theme ("Color Palette (OSS)")
"""

from thonny import get_workbench
from thonny.plugins.flat_ui_themes import flat

DRACULA = dict(
    frame_background="#21222c",  # ANSI black
    text_background="#282a36",  # background
    normal_detail="#44475a",  # current line / selection
    high_detail="#6272a4",  # comment
    low_detail="#44475a",  # current line / selection
    scrollbar_background="#44475a",  # current line / selection
    trough_background="#21222c",  # ANSI black
    active_tab_background="#282a36",  # background
    normal_foreground="#f8f8f2",  # foreground
    high_foreground="#ffffff",
    low_foreground="#6272a4",  # comment
    link_foreground="#bd93f9",  # purple
    tip_background="#44475a",  # current line / selection
    tip_foreground="#f8f8f2",  # foreground
)

ALUCARD = dict(
    frame_background="#f3ead6",  # adapted warm tint of the background
    text_background="#fffbeb",  # background
    normal_detail="#cfcfde",  # selection
    high_detail="#b4b4d8",  # adapted darker selection
    low_detail="#cfcfde",  # selection
    scrollbar_background="#cfcfde",  # selection
    trough_background="#f3ead6",  # adapted warm tint of the background
    active_tab_background="#fffbeb",  # background
    normal_foreground="#1f1f1f",  # foreground
    high_foreground="#000000",
    low_foreground="#6c664b",  # comment
    link_foreground="#644ac9",  # purple
    tip_background="#cfcfde",  # selection
    tip_foreground="#1f1f1f",  # foreground
    custom_menubar=0,
)


def load_plugin() -> None:
    wb = get_workbench()
    dark_images = {"tab-close-active": "tab-close-active-dark"}

    wb.add_ui_theme("Dracula", "Clean Dark", flat(**DRACULA), images=dark_images)
    wb.add_ui_theme("Alucard", "Enhanced Clam", flat(**ALUCARD))

    wb.add_look("Dracula", "Dracula", "Dracula")
    wb.add_look("Alucard", "Alucard", "Alucard")
