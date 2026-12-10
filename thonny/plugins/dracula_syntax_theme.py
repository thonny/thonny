"""Dracula and Alucard syntax themes.

Dracula colors and token mapping follow the official Dracula specification:
https://spec.draculatheme.com (MIT license, (c) 2023 Dracula Theme)
keyword=pink, string=yellow, constant/number=purple, function=green,
class=builtins=cyan, comment=#6272a4. The ANSI 16 colors are the official ones.

Alucard uses the officially published light palette of the Dracula family:
https://github.com/dracula/dracula-theme ("Color Palette (OSS)"). It defines
12 colors and no ANSI set, so the ANSI 16 colors and the fill colors are
adapted from its palette; token semantics carry over from the Dracula spec.
"""

from thonny import get_workbench
from thonny.plugins.syntax_theme_utils import blend, build_syntax_theme

DRACULA = dict(
    foreground="#f8f8f2",  # foreground
    background="#282a36",  # background
    cursor="#f8f8f2",  # foreground
    gutter_foreground="#6272a4",  # comment
    gutter_background="#21222c",  # ANSI black
    current_line="#44475a",  # current line
    selection="#44475a",  # selection
    selection_foreground="#f8f8f2",  # foreground
    keyword="#ff79c6",  # pink
    builtin="#8be9fd",  # cyan
    number="#bd93f9",  # purple
    string="#f1fa8c",  # yellow
    comment="#6272a4",  # comment
    magic="#ffb86c",  # orange
    function="#50fa7b",  # green
    type="#8be9fd",  # cyan
    value="#ffb86c",  # orange
    stdin="#8be9fd",  # cyan
    stdout="#f8f8f2",  # foreground
    error="#ff5555",  # red
    link="#bd93f9",  # purple
    paren="#bd93f9",  # purple
    found="#bd93f9",  # purple
    current_found_foreground="#282a36",  # background
    current_found_background="#ff5555",  # red
    open_string_background="#44475a",  # current line
    tab_background="#44475a",  # current line
    unclosed_expression_background="#21222c",  # ANSI black
    matched_name_background="#44475a",  # current line
    expression_box_background="#44475a",  # current line
    active_focus_background=blend("#ff79c6", "#282a36", 0.7),  # pink towards background
    completed_focus_background=blend("#f8f8f2", "#282a36", 0.85),  # foreground towards background
    exception_focus_background=blend("#ff5555", "#282a36", 0.7),  # red towards background
    ansi16=" ".join(
        [
            "#21222c",  # black
            "#ff5555",  # red
            "#50fa7b",  # green
            "#f1fa8c",  # yellow
            "#bd93f9",  # blue (purple)
            "#ff79c6",  # magenta (pink)
            "#8be9fd",  # cyan
            "#f8f8f2",  # white (foreground)
            "#6272a4",  # bright black (comment)
            "#ff6e6e",  # bright red
            "#69ff94",  # bright green
            "#ffffa5",  # bright yellow
            "#d6acff",  # bright blue
            "#ff92df",  # bright magenta
            "#a4ffff",  # bright cyan
            "#ffffff",  # bright white
        ]
    ),
)

ALUCARD = dict(
    foreground="#1f1f1f",  # foreground
    background="#fffbeb",  # background
    cursor="#1f1f1f",  # foreground
    gutter_foreground="#6c664b",  # comment
    gutter_background="#f4eedd",  # adapted warm tint of the background
    current_line="#f4eedd",  # adapted warm tint of the background
    selection="#cfcfde",  # selection
    selection_foreground="#1f1f1f",  # foreground
    keyword="#a3144d",  # pink
    builtin="#036a96",  # cyan
    number="#644ac9",  # purple
    string="#846e15",  # yellow
    comment="#6c664b",  # comment
    magic="#a34d14",  # orange
    function="#14710a",  # green
    type="#036a96",  # cyan
    value="#a34d14",  # orange
    stdin="#036a96",  # cyan
    stdout="#1f1f1f",  # foreground
    error="#cb3a2a",  # red
    link="#644ac9",  # purple
    paren="#644ac9",  # purple
    found="#644ac9",  # purple
    current_found_foreground="#fffbeb",  # background
    current_found_background="#cb3a2a",  # red
    open_string_background="#cfcfde",  # selection
    tab_background="#f4eedd",  # adapted warm tint of the background
    unclosed_expression_background="#e8dfc8",  # adapted warm tint
    matched_name_background="#cfcfde",  # selection
    expression_box_background="#cfcfde",  # selection
    active_focus_background=blend("#a3144d", "#fffbeb", 0.7),  # pink towards background
    completed_focus_background=blend("#1f1f1f", "#fffbeb", 0.85),  # foreground towards background
    exception_focus_background=blend("#cb3a2a", "#fffbeb", 0.7),  # red towards background
    ansi16=" ".join(
        [
            "#1f1f1f",  # black (foreground)
            "#cb3a2a",  # red
            "#14710a",  # green
            "#846e15",  # yellow
            "#644ac9",  # blue (purple)
            "#a3144d",  # magenta (pink)
            "#036a96",  # cyan
            "#6c664b",  # white (comment)
            "#989481",  # bright black (comment blended towards white)
            "#db756a",  # bright red
            "#5b9c54",  # bright green
            "#a99a5b",  # bright yellow
            "#9380d9",  # bright blue
            "#bf5b82",  # bright magenta
            "#4f97b6",  # bright cyan
            "#ffffff",  # bright white
        ]
    ),
)


def dracula() -> dict:
    return build_syntax_theme(DRACULA)


def alucard() -> dict:
    return build_syntax_theme(ALUCARD)


def load_plugin() -> None:
    wb = get_workbench()
    wb.add_syntax_theme("Dracula", None, dracula)
    wb.add_syntax_theme("Alucard", None, alucard)
