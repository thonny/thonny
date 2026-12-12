"""Tokyo Night UI themes.

Colors follow the official Tokyo Night palette:
https://github.com/folke/tokyonight.nvim (Apache-2.0 license)
"""

from thonny import get_workbench
from thonny.plugins.flat_ui_themes import flat

NIGHT = dict(
    frame_background="#16161e",  # bg_dark
    text_background="#1a1b26",  # bg
    normal_detail="#292e42",  # bg_highlight
    high_detail="#394b70",  # blue7
    low_detail="#1f2335",  # bg_dark
    scrollbar_background="#414868",  # terminal_black
    trough_background="#16161e",  # bg_dark
    active_tab_background="#1a1b26",  # bg
    normal_foreground="#c0caf5",  # fg
    high_foreground="#ffffff",
    low_foreground="#565f89",  # comment
    link_foreground="#7aa2f7",  # blue
    tip_background="#292e42",  # bg_highlight
    tip_foreground="#c0caf5",  # fg
)

STORM = dict(
    frame_background="#1f2335",  # bg_dark
    text_background="#24283b",  # bg
    normal_detail="#292e42",  # bg_highlight
    high_detail="#394b70",  # blue7
    low_detail="#1b1e2d",  # bg_dark1
    scrollbar_background="#414868",  # terminal_black
    trough_background="#1f2335",  # bg_dark
    active_tab_background="#24283b",  # bg
    normal_foreground="#c0caf5",  # fg
    high_foreground="#ffffff",
    low_foreground="#565f89",  # comment
    link_foreground="#7aa2f7",  # blue
    tip_background="#292e42",  # bg_highlight
    tip_foreground="#c0caf5",  # fg
)


def load_plugin() -> None:
    wb = get_workbench()
    dark_images = {"tab-close-active": "tab-close-active-dark"}

    wb.add_ui_theme("Tokyo Night", "Clean Dark", flat(**NIGHT), images=dark_images)
    wb.add_ui_theme("Tokyo Night Storm", "Clean Dark", flat(**STORM), images=dark_images)

    wb.add_look("Tokyo Night", "Tokyo Night", "Tokyo Night")
    wb.add_look("Tokyo Night Storm", "Tokyo Night Storm", "Tokyo Night Storm")
