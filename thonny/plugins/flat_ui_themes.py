from typing import Optional

from thonny.misc_utils import running_on_windows
from thonny.ui_utils import scale
from thonny.workbench import UiThemeSettings


def flat(
    frame_background: str,
    text_background: str,
    normal_detail: str,
    high_detail: str,
    low_detail: str,
    scrollbar_background: str,
    trough_background: str,
    active_tab_background: str,
    normal_foreground: str,
    high_foreground: str,
    low_foreground: str,
    link_foreground: str,
    tip_background: str,
    tip_foreground: str,
    custom_menubar: Optional[
        int
    ] = None,  # NB! Should be 1 or 0, not True or False (Tk would convert False to "False")
) -> UiThemeSettings:
    """Builds a flat, modern UI theme from a small palette.

    The structure follows the Clean family (based on ttk's clam theme).
    New themes should override every color-bearing option below, so that
    the parent theme's colors don't leak through.
    """
    # https://wiki.tcl.tk/37973 (Changing colors)
    # https://github.com/tcltk/tk/blob/master/library/ttk/clamTheme.tcl
    # https://github.com/tcltk/tk/blob/master/generic/ttk/ttkClamTheme.c

    if active_tab_background == "normal_detail":
        active_tab_background = normal_detail
    elif active_tab_background == "frame_background":
        active_tab_background = frame_background

    return {
        ".": {
            "configure": {
                "foreground": normal_foreground,
                "background": frame_background,
                "lightcolor": frame_background,
                "darkcolor": frame_background,
                "bordercolor": low_detail,
                "selectbackground": high_detail,
                "selectforeground": high_foreground,
            },
            "map": {
                "foreground": [("disabled", low_foreground), ("active", high_foreground)],
                "background": [("disabled", frame_background), ("active", high_detail)],
                "selectbackground": [("!focus", low_detail)],
                "selectforeground": [("!focus", normal_foreground)],
            },
        },
        "TNotebook": {
            # https://github.com/tcltk/tk/blob/master/generic/ttk/ttkNotebook.c
            "configure": {
                "bordercolor": low_detail,
                "tabmargins": [scale(1), 0, 0, 0],  # Margins around tab row
            }
        },
        "ButtonNotebook.TNotebook": {"configure": {"bordercolor": low_detail}},
        "ViewNotebook.TNotebook": {"configure": {"bordercolor": low_detail}},
        "TNotebook.Tab": {
            "configure": {"background": frame_background, "bordercolor": low_detail},
            "map": {
                "background": [
                    ("selected", active_tab_background),
                    ("!selected", "!active", frame_background),
                    ("active", "!selected", frame_background),
                ],
                "bordercolor": [("selected", low_detail), ("!selected", low_detail)],
                "lightcolor": [
                    ("selected", active_tab_background),
                    ("!selected", frame_background),
                ],
            },
        },
        "CustomNotebook": {
            "configure": {
                "bordercolor": high_detail,
            }
        },
        "CustomNotebook.Tab": {
            "configure": {
                "background": frame_background,
                "activebackground": active_tab_background,
                "hoverbackground": normal_detail,
                "indicatorbackground": active_tab_background,
                "dynamic_border": 1,
            }
        },
        "TextPanedWindow": {"configure": {"background": text_background}},
        "Treeview": {
            "configure": {"background": text_background, "borderwidth": 0, "relief": "flat"},
            "map": {
                "background": [
                    ("selected", "focus", high_detail),
                    ("selected", "!focus", low_detail),
                ],
                "foreground": [
                    ("selected", "focus", high_foreground),
                    ("selected", "!focus", normal_foreground),
                ],
            },
        },
        "Heading": {
            # Used by HeadingStripe
            "configure": {
                "background": active_tab_background,
                "lightcolor": active_tab_background,
                "darkcolor": active_tab_background,
                "borderwidth": 1,
                "topmost_pixels_to_hide": 2,
            },
            "map": {
                "background": [
                    ("!active", active_tab_background),
                    ("active", active_tab_background),
                ]
            },
        },
        "Treeview.Heading": {
            # https://stackoverflow.com/questions/32051780/how-to-edit-the-style-of-a-heading-in-treeview-python-ttk
            "configure": {
                "background": active_tab_background,
                "lightcolor": active_tab_background,
                "darkcolor": active_tab_background,
                "borderwidth": 1,
                "topmost_pixels_to_hide": 2,
            },
            "map": {
                "background": [
                    ("!active", active_tab_background),
                    ("active", active_tab_background),
                ]
            },
        },
        "TEntry": {
            "configure": {
                "fieldbackground": text_background,
                "lightcolor": text_background,
                "insertcolor": normal_foreground,
                "borderwidth": 1,
            },
            "map": {
                "background": [("readonly", text_background)],
                "bordercolor": [],
                "lightcolor": [("focus", high_detail)],
                "darkcolor": [],
            },
        },
        "TCombobox": {
            "configure": {
                "background": text_background,
                "fieldbackground": text_background,
                "selectbackground": text_background,
                "lightcolor": text_background,
                "darkcolor": text_background,
                "bordercolor": high_detail,
                "arrowcolor": normal_foreground,
                "foreground": normal_foreground,
                "selectforeground": normal_foreground,
            },
            "map": {
                "background": [("active", frame_background), ("readonly", frame_background)],
                "fieldbackground": [],
                "selectbackground": [],
                "selectforeground": [],
                "foreground": [],
                "arrowcolor": [],
            },
        },
        "TScrollbar": {
            "configure": {
                "gripcount": 0,
                "gripsize": 0,
                "borderwidth": 0,
                "padding": scale(1.15),
                "relief": "solid",
                "background": scrollbar_background,
                "darkcolor": trough_background,
                "lightcolor": trough_background,
                "bordercolor": trough_background,
                "troughcolor": trough_background,
                "arrowsize": scale(7),  # affects bar size as well, even without arrows
            },
            "map": {
                "background": [
                    ("!disabled", scrollbar_background),
                    ("disabled", trough_background),
                ],
                "darkcolor": [("!disabled", trough_background), ("disabled", trough_background)],
                "lightcolor": [("!disabled", trough_background), ("disabled", trough_background)],
            },
        },
        "Vertical.TScrollbar": {
            # Remove scrollbar buttons/arrows:
            "layout": [
                (
                    "Vertical.Scrollbar.trough",
                    {
                        "sticky": "ns",
                        "children": [
                            (
                                "Vertical.Scrollbar.padding",
                                {
                                    "sticky": "nswe",
                                    "children": [
                                        (
                                            "Vertical.Scrollbar.thumb",
                                            {"expand": 1, "sticky": "nswe"},
                                        )
                                    ],
                                },
                            ),
                        ],
                    },
                )
            ]
        },
        "Horizontal.TScrollbar": {
            # Remove scrollbar buttons/arrows:
            "layout": [
                (
                    "Horizontal.Scrollbar.trough",
                    {
                        "sticky": "we",
                        "children": [
                            (
                                "Horizontal.Scrollbar.padding",
                                {
                                    "sticky": "nswe",
                                    "children": [
                                        (
                                            "Horizontal.Scrollbar.thumb",
                                            {"expand": 1, "sticky": "nswe"},
                                        )
                                    ],
                                },
                            ),
                        ],
                    },
                )
            ],
            "map": {
                "background": [("disabled", trough_background), ("!disabled", normal_detail)],
                "troughcolor": [("disabled", trough_background)],
                "bordercolor": [("disabled", trough_background)],
                "darkcolor": [("disabled", trough_background)],
                "lightcolor": [("disabled", trough_background)],
            },
        },
        "TButton": {
            "configure": {
                "background": normal_detail,
                "foreground": normal_foreground,
                "lightcolor": normal_detail,
                "darkcolor": normal_detail,
            },
            "map": {
                "foreground": [("disabled", low_foreground), ("alternate", high_foreground)],
                "background": [("pressed", low_detail), ("active", high_detail)],
                "bordercolor": [("alternate", high_detail)],
                "lightcolor": [("active", normal_detail), ("alternate", normal_detail)],
                "darkcolor": [("active", normal_detail), ("alternate", normal_detail)],
            },
        },
        "TCheckbutton": {
            "configure": {
                "indicatorforeground": normal_foreground,
                "indicatorbackground": text_background,
            },
            "map": {
                "indicatorforeground": [
                    ("disabled", "alternate", low_foreground),
                    ("disabled", low_foreground),
                ],
                "indicatorbackground": [
                    ("disabled", "alternate", text_background),
                    ("disabled", text_background),
                ],
            },
        },
        "TRadiobutton": {
            "configure": {
                "indicatorforeground": normal_foreground,
                "indicatorbackground": text_background,
            },
            "map": {
                "indicatorforeground": [
                    ("disabled", "alternate", low_foreground),
                    ("disabled", low_foreground),
                ]
            },
        },
        "Toolbutton": {
            "configure": {"background": frame_background},
            "map": {"background": [("disabled", frame_background), ("active", high_detail)]},
        },
        "CustomToolbutton": {
            "configure": {
                "background": frame_background,
                "activebackground": high_detail,
                "foreground": normal_foreground,
            }
        },
        "TLabel": {"configure": {"foreground": normal_foreground}},
        "Url.TLabel": {"configure": {"foreground": link_foreground}},
        "Tip.TLabel": {"configure": {"foreground": tip_foreground, "background": tip_background}},
        "Tip.TFrame": {"configure": {"background": tip_background}},
        "Tooltip": {
            "configure": {"background": tip_background, "foreground": tip_foreground},
        },
        "TScale": {
            "configure": {
                "background": high_detail,
                "troughcolor": normal_detail,
                "lightcolor": high_detail,
                "darkcolor": high_detail,
                "gripcount": 0,
                "gripsize": 0,
            },
            "map": {"background": [], "troughcolor": []},
        },
        "TScale.slider": {
            "configure": {
                "background": high_detail,
                "troughcolor": normal_detail,
                "lightcolor": high_detail,
                "darkcolor": high_detail,
            }
        },
        "ViewBody.TFrame": {"configure": {"background": text_background}},
        "ViewToolbar.TFrame": {"configure": {"background": active_tab_background}},
        "ViewToolbar.Toolbutton": {"configure": {"background": active_tab_background}},
        "ViewTab.TLabel": {"configure": {"background": active_tab_background, "padding": [5, 0]}},
        "ViewToolbar.TLabel": {
            "configure": {
                "background": active_tab_background,
                "lightcolor": active_tab_background,
                "darkcolor": active_tab_background,
                "bordercolor": active_tab_background,
                "borderwidth": 1,
                "padding": [scale(4), 0],
            }
        },
        "Active.ViewTab.TLabel": {
            "configure": {
                "foreground": high_foreground,
                "background": active_tab_background,
                "lightcolor": active_tab_background,
                "darkcolor": active_tab_background,
                "relief": "sunken",
                "bordercolor": high_detail,
                "borderwidth": 1,
            },
            "map": {
                "lightcolor": [("hover", active_tab_background)],
                "bordercolor": [("hover", high_detail)],
                "background": [("hover", active_tab_background)],
                "darkcolor": [("hover", active_tab_background)],
                "relief": [("hover", "sunken")],
                "borderwidth": [("hover", 1)],
            },
        },
        "Inactive.ViewTab.TLabel": {
            "configure": {"foreground": low_foreground},
            "map": {
                "foreground": [("hover", normal_foreground)],
                "background": [("hover", normal_detail)],
            },
        },
        "Text": {"configure": {"background": text_background, "foreground": normal_foreground}},
        "Gutter": {"configure": {"background": low_detail, "foreground": low_foreground}},
        "Listbox": {
            "configure": {
                "background": text_background,
                "foreground": normal_foreground,
                "selectbackground": high_detail,
                "selectforeground": high_foreground,
                "disabledforeground": low_foreground,
                "highlightbackground": normal_detail,
                "highlightcolor": high_detail,
                "highlightthickness": 0,
            }
        },
        "Menubar": {
            "configure": {
                # Regular, system-provided Windows menubar doesn't allow changing colors.
                # custom=True replaces it with a custom-built menubar.
                "custom": running_on_windows() if custom_menubar is None else custom_menubar,
                "background": frame_background,
                "foreground": normal_foreground,
                "activebackground": normal_foreground,
                "activeforeground": frame_background,
                "relief": "flat",
            }
        },
        "Menu": {
            "configure": {
                "background": normal_detail,
                "foreground": high_foreground,
                "selectcolor": normal_foreground,
                # "borderwidth": 0, # Interacts badly with right-clicks in Linux
                "activebackground": normal_foreground,
                "activeforeground": frame_background,
                # "activeborderwidth": 0, # Interacts badly with right-clicks in Linux
                "relief": "flat",
            }
        },
        "CustomMenubarLabel.TLabel": {
            "configure": {"padding": [scale(10), scale(2), 0, scale(15)]}
        },
    }

