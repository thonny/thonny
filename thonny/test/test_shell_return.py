import tkinter
from tkinter import font as tkfont
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

import thonny
from thonny import codeview
from thonny.shell import BaseShellText


@pytest.fixture
def runner():
    runner = MagicMock()
    runner.is_running.return_value = False
    runner.is_waiting_toplevel_command.return_value = True
    return runner


@pytest.fixture
def shell_text(monkeypatch, runner):
    try:
        root = tkinter.Tk()
    except tkinter.TclError as e:
        pytest.skip(f"Tk is not available: {e}")
    root.withdraw()

    bells = []

    def bell():
        bells.append(1)
        assert len(bells) < 10, "endless delete loop"

    options = {
        "edit.indent_width": 4,
        "edit.tab_width": 4,
        "shell.max_lines": 1000,
        "shell.squeeze_threshold": 1000,
    }
    workbench = MagicMock()
    workbench.get_option.side_effect = lambda name, default=None: options.get(name, False)
    workbench.get_local_cwd.return_value = "."
    workbench.bell = bell
    monkeypatch.setattr(thonny, "_workbench", workbench)
    monkeypatch.setattr(thonny, "_runner", runner)
    colors = {"background": "white", "foreground": "black"}
    monkeypatch.setattr(
        codeview,
        "_syntax_options",
        {tag: colors for tag in ("TEXT", "GUTTER", "current_line")},
    )
    _fonts = [
        tkfont.Font(name=name, family="Courier")
        for name in ("BoldEditorFont", "EditorFont", "IOFont")
    ]

    text = BaseShellText(root)
    text.direct_insert("1.0", "a b\n>>> ")
    for mark in ("input_start", "output_insert", "output_end"):
        text.mark_set(mark, "end-1c")
        text.mark_gravity(mark, "left")

    yield text

    root.destroy()


def press_return(text):
    text.perform_return(SimpleNamespace(widget=text, state=0, keysym="Return", char="\r"))


@pytest.mark.parametrize(
    "user_input,cursor,expected",
    [
        ("print(", "input_start", "\nprint("),
        ("if x:\n    y", "input_start", "\nif x:\n    y"),
        ("    if x:", "input_start+4c", "\nif x:"),
    ],
)
def test_return_at_start_of_input(shell_text, runner, user_input, cursor, expected):
    shell_text.insert("input_start", user_input)
    shell_text.mark_set("insert", cursor)

    press_return(shell_text)

    assert shell_text.get("input_start", "end-1c") == expected
    runner.send_command.assert_not_called()


@pytest.mark.parametrize(
    "cursor,selection",
    [
        ("input_start-1c", None),  # inside the prompt
        ("1.1", None),  # in older output
        ("input_start+2c", ("1.1", "input_start+2c")),
    ],
)
def test_return_outside_input_changes_nothing(shell_text, runner, cursor, selection):
    shell_text.insert("input_start", "if x:")
    shell_text.mark_set("insert", cursor)
    if selection:
        shell_text.tag_add("sel", *selection)

    press_return(shell_text)

    assert shell_text.get("1.0", "end-1c") == "a b\n>>> if x:"
    runner.send_command.assert_not_called()
