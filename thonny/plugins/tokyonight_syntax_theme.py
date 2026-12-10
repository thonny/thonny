"""Tokyo Night syntax themes.

Colors follow the official Tokyo Night palette and mapping:
https://github.com/folke/tokyonight.nvim (Apache-2.0 license)

Token mapping follows the official implementation (groups/base.lua):
keyword=cyan, string=green, function=blue, type=blue1, constant/number=orange,
identifier=magenta, operator=blue5, comment=#565f89. Night and Storm share
the accent colors; they differ only in the backgrounds and in ANSI color 0.
"""

from thonny import get_workbench
from thonny.plugins.syntax_theme_utils import blend, build_syntax_theme

_ACCENTS = dict(
    foreground="#c0caf5",  # fg
    cursor="#c0caf5",  # fg
    gutter_foreground="#3b4261",  # fg_gutter
    selection_foreground="#c0caf5",  # fg
    keyword="#7dcfff",  # cyan
    builtin="#7aa2f7",  # blue
    number="#ff9e64",  # orange
    string="#9ece6a",  # green
    comment="#565f89",  # comment
    magic="#bb9af7",  # magenta
    function="#7aa2f7",  # blue
    type="#2ac3de",  # blue1
    value="#e0af68",  # yellow
    stdin="#7aa2f7",  # blue
    stdout="#c0caf5",  # fg
    error="#f7768e",  # red
    link="#7aa2f7",  # blue
    paren="#ff9e64",  # orange
    found="#89ddff",  # blue5
)

_ANSI16_TAIL = [
    "#f7768e",  # red
    "#9ece6a",  # green
    "#e0af68",  # yellow
    "#7aa2f7",  # blue
    "#bb9af7",  # magenta
    "#7dcfff",  # cyan
    "#a9b1d6",  # white (fg_dark)
    "#414868",  # bright black (terminal_black)
    "#ff899d",  # bright red
    "#9fe044",  # bright green
    "#faba4a",  # bright yellow
    "#8db0ff",  # bright blue
    "#c7a9ff",  # bright magenta
    "#a4daff",  # bright cyan
    "#c0caf5",  # bright white (fg)
]


def _palette(
    background: str,
    bg_dark: str,
    bg_dark1: str,
    bg_highlight: str,
    bg_visual: str,
    ansi_black: str,
) -> dict:
    palette = dict(
        _ACCENTS,
        background=background,
        gutter_background=bg_dark,
        current_line=bg_dark,
        selection=bg_visual,
        open_string_background=bg_highlight,
        tab_background=bg_highlight,
        unclosed_expression_background=bg_dark1,
        matched_name_background=bg_highlight,
        expression_box_background=bg_highlight,
        active_focus_background=blend(_ACCENTS["keyword"], background, 0.7),
        completed_focus_background=blend(_ACCENTS["foreground"], background, 0.85),
        exception_focus_background=blend(_ACCENTS["error"], background, 0.7),
        current_found_foreground=background,
        current_found_background=_ACCENTS["error"],
        ansi16=" ".join([ansi_black] + _ANSI16_TAIL),
    )
    return palette


NIGHT = _palette(
    background="#1a1b26",
    bg_dark="#16161e",
    bg_dark1="#0c0e14",
    bg_highlight="#292e42",
    bg_visual="#283457",
    ansi_black="#15161e",
)

STORM = _palette(
    background="#24283b",
    bg_dark="#1f2335",
    bg_dark1="#1b1e2d",
    bg_highlight="#292e42",
    bg_visual="#2e3c64",
    ansi_black="#1d202f",
)


def tokyonight_night() -> dict:
    return build_syntax_theme(NIGHT)


def tokyonight_storm() -> dict:
    return build_syntax_theme(STORM)


def load_plugin() -> None:
    wb = get_workbench()
    wb.add_syntax_theme("Tokyo Night", None, tokyonight_night)
    wb.add_syntax_theme("Tokyo Night Storm", None, tokyonight_storm)
