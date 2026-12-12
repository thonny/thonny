"""Helpers shared by the syntax themes which are built from official theme specifications."""

from typing import Dict, List, Sequence

from thonny.workbench import SyntaxThemeSettings


def blend(color: str, other: str, fraction: float) -> str:
    """Mixes two "#rrggbb" colors. fraction 0.0 gives color, 1.0 gives other."""
    r1, g1, b1 = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    r2, g2, b2 = int(other[1:3], 16), int(other[3:5], 16), int(other[5:7], 16)
    return "#{0:02x}{1:02x}{2:02x}".format(
        round(r1 + (r2 - r1) * fraction),
        round(g1 + (g2 - g1) * fraction),
        round(b1 + (b2 - b1) * fraction),
    )


def ansi16_tags(fore: str, back: str, colors: Sequence[str]) -> SyntaxThemeSettings:
    """Builds the ANSI color tags ("black_fg" ... "dim_back_bg") of a syntax theme.

    colors must contain 16 hex colors: the 8 normal ANSI colors followed by
    the 8 bright ones. The dim variants are computed by blending each color
    halfway towards the background.
    """
    names = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
    result: SyntaxThemeSettings = {}

    for i, name in enumerate(names + ["bright_" + name for name in names]):
        result[name + "_fg"] = {"foreground": colors[i]}
        result[name + "_bg"] = {"background": colors[i]}

    for name in ["dim_" + name for name in names]:
        dim = blend(colors[names.index(name[4:])], back, 0.5)
        result[name + "_fg"] = {"foreground": dim}
        result[name + "_bg"] = {"background": dim}

    result["fore_fg"] = {"foreground": fore}
    result["fore_bg"] = {"background": fore}
    result["bright_fore_fg"] = {"foreground": blend(fore, "#ffffff", 0.25)}
    result["bright_fore_bg"] = {"background": blend(fore, "#ffffff", 0.25)}
    result["dim_fore_fg"] = {"foreground": blend(fore, back, 0.5)}
    result["dim_fore_bg"] = {"background": blend(fore, back, 0.5)}
    result["back_fg"] = {"foreground": back}
    result["back_bg"] = {"background": back}
    result["bright_back_fg"] = {"foreground": blend(back, "#ffffff", 0.25)}
    result["bright_back_bg"] = {"background": blend(back, "#ffffff", 0.25)}
    result["dim_back_fg"] = {"foreground": blend(back, fore, 0.2)}
    result["dim_back_bg"] = {"background": blend(back, fore, 0.2)}

    return result


def build_syntax_theme(palette: Dict[str, str]) -> SyntaxThemeSettings:
    """Builds a complete syntax theme from a palette of named colors.

    See the palette definitions in catppuccin_syntax_theme.py,
    tokyonight_syntax_theme.py and dracula_syntax_theme.py for the
    expected keys and their meaning.
    """
    result: SyntaxThemeSettings = {
        "TEXT": {
            "foreground": palette["foreground"],
            "insertbackground": palette["cursor"],
            "background": palette["background"],
        },
        "GUTTER": {
            "foreground": palette["gutter_foreground"],
            "background": palette["gutter_background"],
        },
        "breakpoint": {"foreground": palette["error"]},
        "current_line": {"background": palette["current_line"]},
        "sel": {
            "foreground": palette["selection_foreground"],
            "background": palette["selection"],
        },
        "definition": {"foreground": palette["function"]},
        "class_definition": {"foreground": palette["type"]},
        "function_definition": {"foreground": palette["function"]},
        "fstring_brace": {"foreground": palette["paren"]},
        "string": {"foreground": palette["string"]},
        "string3": {"foreground": palette["string"]},
        "open_string": {
            "foreground": palette["string"],
            "background": palette["open_string_background"],
        },
        "open_string3": {
            "foreground": palette["string"],
            "background": palette["open_string_background"],
        },
        "tab": {"background": palette["tab_background"]},
        "keyword": {"foreground": palette["keyword"]},
        "builtin": {"foreground": palette["builtin"]},
        "number": {"foreground": palette["number"]},
        "comment": {"foreground": palette["comment"], "font": "ItalicEditorFont"},
        "welcome": {"foreground": palette["comment"]},
        "magic": {"foreground": palette["magic"]},
        # shell
        "prompt": {"foreground": palette["keyword"], "font": "BoldEditorFont"},
        "stdin": {"foreground": palette["stdin"]},
        "stdout": {"foreground": palette["stdout"]},
        "stderr": {"foreground": palette["error"]},
        "value": {"foreground": palette["value"]},
        "function_call": {"foreground": palette["function"]},
        "method_call": {"foreground": palette["function"]},
        "hyperlink": {"foreground": palette["link"], "underline": True},
        "name_link": {"underline": True},
        # paren matcher
        "surrounding_parens": {
            "foreground": palette["paren"],
            "font": "BoldEditorFont",
        },
        "unclosed_expression": {"background": palette["unclosed_expression_background"]},
        # find/replace
        "found": {"foreground": palette["found"], "underline": True},
        "current_found": {
            "foreground": palette["current_found_foreground"],
            "background": palette["current_found_background"],
        },
        "matched_name": {"background": palette["matched_name_background"]},
        "local_name": {"font": "ItalicEditorFont"},
        # debugger
        "active_focus": {
            "background": palette["active_focus_background"],
            "borderwidth": 1,
            "relief": "solid",
        },
        "suspended_focus": {"background": "", "borderwidth": 1, "relief": "solid"},
        "completed_focus": {
            "background": palette["completed_focus_background"],
            "borderwidth": 1,
            "relief": "flat",
        },
        "exception_focus": {
            "background": palette["exception_focus_background"],
            "borderwidth": 1,
            "relief": "solid",
        },
        "expression_box": {
            "background": palette["expression_box_background"],
            "foreground": palette["foreground"],
        },
        "intense_io": {"font": "BoldIOFont"},
        "italic_io": {"font": "ItalicIOFont"},
        "intense_italic_io": {"font": "BoldItalicIOFont"},
        "underline": {"underline": True},
        "strikethrough": {"overstrike": True},
    }

    ansi: List[str] = palette["ansi16"].split()
    result.update(ansi16_tags(palette["foreground"], palette["background"], ansi))

    return result
