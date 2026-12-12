"""Catppuccin syntax themes.

Colors follow the official Catppuccin palette and style guide:
https://github.com/catppuccin/catppuccin (MIT license, (c) 2021 Catppuccin)

Token mapping follows the style guide's editor semantics:
keyword=mauve, string=green, number=peach, comment=overlay2, function=blue,
class=yellow, builtins=red, macros=rosewater. The ANSI 16 colors are the
official ones. Where the guide prescribes translucent fills (selection,
cursor line), the nearest solid palette color is used, as Tk doesn't
support alpha colors.
"""

from thonny import get_workbench
from thonny.plugins.syntax_theme_utils import blend, build_syntax_theme

MOCHA = dict(
    foreground="#cdd6f4",  # text
    background="#1e1e2e",  # base
    cursor="#f5e0dc",  # rosewater
    gutter_foreground="#7f849c",  # overlay1
    gutter_background="#181825",  # mantle
    current_line="#181825",  # mantle
    selection="#45475a",  # surface1
    selection_foreground="#cdd6f4",  # text
    keyword="#cba6f7",  # mauve
    builtin="#f38ba8",  # red
    number="#fab387",  # peach
    string="#a6e3a1",  # green
    comment="#9399b2",  # overlay2
    magic="#f5e0dc",  # rosewater
    function="#89b4fa",  # blue
    type="#f9e2af",  # yellow
    value="#f9e2af",  # yellow
    stdin="#89b4fa",  # blue
    stdout="#cdd6f4",  # text
    error="#f38ba8",  # red
    link="#89b4fa",  # blue
    paren="#b4befe",  # lavender
    found="#b4befe",  # lavender
    current_found_foreground="#11111b",  # crust
    current_found_background="#f38ba8",  # red
    open_string_background="#313244",  # surface0
    tab_background="#313244",  # surface0
    unclosed_expression_background="#11111b",  # crust
    matched_name_background="#313244",  # surface0
    expression_box_background="#313244",  # surface0
    active_focus_background=blend("#cba6f7", "#1e1e2e", 0.7),  # mauve towards base
    completed_focus_background=blend("#cdd6f4", "#1e1e2e", 0.85),  # text towards base
    exception_focus_background=blend("#f38ba8", "#1e1e2e", 0.7),  # red towards base
    ansi16=" ".join(
        [
            "#45475a",  # black (surface1)
            "#f38ba8",  # red
            "#a6e3a1",  # green
            "#f9e2af",  # yellow
            "#89b4fa",  # blue
            "#f5c2e7",  # magenta (pink)
            "#94e2d5",  # cyan (teal)
            "#a6adc8",  # white (subtext0)
            "#585b70",  # bright black (surface2)
            "#f37799",  # bright red
            "#89d88b",  # bright green
            "#ebd391",  # bright yellow
            "#74a8fc",  # bright blue
            "#f2aede",  # bright magenta
            "#6bd7ca",  # bright cyan
            "#bac2de",  # bright white (subtext1)
        ]
    ),
)

LATTE = dict(
    foreground="#4c4f69",  # text
    background="#eff1f5",  # base
    cursor="#dc8a78",  # rosewater
    gutter_foreground="#8c8fa1",  # overlay1
    gutter_background="#e6e9ef",  # mantle
    current_line="#e6e9ef",  # mantle
    selection="#ccd0da",  # surface0
    selection_foreground="#4c4f69",  # text
    keyword="#8839ef",  # mauve
    builtin="#d20f39",  # red
    number="#fe640b",  # peach
    string="#40a02b",  # green
    comment="#7c7f93",  # overlay2
    magic="#dc8a78",  # rosewater
    function="#1e66f5",  # blue
    type="#df8e1d",  # yellow
    value="#df8e1d",  # yellow
    stdin="#1e66f5",  # blue
    stdout="#4c4f69",  # text
    error="#d20f39",  # red
    link="#1e66f5",  # blue
    paren="#7287fd",  # lavender
    found="#7287fd",  # lavender
    current_found_foreground="#dce0e8",  # crust
    current_found_background="#d20f39",  # red
    open_string_background="#ccd0da",  # surface0
    tab_background="#e6e9ef",  # mantle
    unclosed_expression_background="#dce0e8",  # crust
    matched_name_background="#ccd0da",  # surface0
    expression_box_background="#ccd0da",  # surface0
    active_focus_background=blend("#8839ef", "#eff1f5", 0.7),  # mauve towards base
    completed_focus_background=blend("#4c4f69", "#eff1f5", 0.85),  # text towards base
    exception_focus_background=blend("#d20f39", "#eff1f5", 0.7),  # red towards base
    ansi16=" ".join(
        [
            "#5c5f77",  # black (subtext1)
            "#d20f39",  # red
            "#40a02b",  # green
            "#df8e1d",  # yellow
            "#1e66f5",  # blue
            "#ea76cb",  # magenta (pink)
            "#179299",  # cyan (teal)
            "#acb0be",  # white (surface2)
            "#6c6f85",  # bright black (subtext0)
            "#de293e",  # bright red
            "#49af3d",  # bright green
            "#eea02d",  # bright yellow
            "#456eff",  # bright blue
            "#fe85d8",  # bright magenta
            "#2d9fa8",  # bright cyan
            "#bcc0cc",  # bright white (surface1)
        ]
    ),
)


def catppuccin_mocha() -> dict:
    return build_syntax_theme(MOCHA)


def catppuccin_latte() -> dict:
    return build_syntax_theme(LATTE)


def load_plugin() -> None:
    wb = get_workbench()
    wb.add_syntax_theme("Catppuccin Mocha", None, catppuccin_mocha)
    wb.add_syntax_theme("Catppuccin Latte", None, catppuccin_latte)
