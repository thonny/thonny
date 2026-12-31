import tkinter
from tkinter import font
from unittest.mock import MagicMock

import pytest

import thonny
from thonny import codeview
from thonny.shell import BaseShellText

OPTIONS = {
    "edit.indent_width": 4,
    "edit.tab_width": 4,
    "shell.max_lines": 1000,
    "shell.squeeze_threshold": 1000,
}


@pytest.fixture
def shell_text(monkeypatch):
    try:
        root = tkinter.Tk()
    except tkinter.TclError as e:
        pytest.skip(f"Tk is not available: {e}")

    root.withdraw()
    monkeypatch.setattr(tkinter, "_default_root", root)
    fonts = [font.Font(root, name=name) for name in ("BoldEditorFont", "EditorFont", "IOFont")]

    workbench = MagicMock()
    workbench.get_option.side_effect = lambda name, default=None: OPTIONS.get(name, False)
    workbench.get_local_cwd.return_value = "."
    workbench.in_heap_mode.return_value = False
    runner = MagicMock()
    runner.is_waiting_toplevel_command.return_value = True
    runner.is_running.return_value = False
    monkeypatch.setattr(thonny, "_workbench", workbench)
    monkeypatch.setattr(thonny, "_runner", runner)
    colors = {"background": "white", "foreground": "black"}
    monkeypatch.setattr(
        codeview, "_syntax_options", {tag: colors for tag in ("TEXT", "GUTTER", "current_line")}
    )

    text = BaseShellText(root)
    for command in ("a = 1", "b = 2"):
        _prompt(text)
        _type(text, command)
        text.perform_return(None)
    _prompt(text)

    yield text

    root.destroy()


def _prompt(text):
    text.mark_set("output_insert", "end-1c")
    text._insert_prompt()
    text.mark_set("input_start", "end-1c")
    text.mark_set("insert", "end-1c")


def _type(text, chars):
    text.intercept_insert("insert", chars)


def _input(text):
    return text.get("input_start", "end-1c")


def _up(text):
    text._arrow_up(None)
    return _input(text)


def _down(text):
    text._arrow_down(None)
    return _input(text)


@pytest.mark.parametrize("typed", ["", "for x in ran", "for x in y:\n    pass"])
def test_down_brings_back_typed_input(shell_text, typed):
    _type(shell_text, typed)
    shell_text.mark_set("insert", "input_start")

    assert _up(shell_text) == "b = 2"
    assert _up(shell_text) == "a = 1"
    assert _up(shell_text) == "a = 1"
    assert _down(shell_text) == "b = 2"
    assert _down(shell_text) == typed
    assert _down(shell_text) == typed


def test_down_without_up_keeps_typed_input(shell_text):
    _type(shell_text, "for x in ran")

    assert _down(shell_text) == "for x in ran"


def test_input_edited_after_coming_back_is_saved_again(shell_text):
    _type(shell_text, "c")
    _up(shell_text)
    _down(shell_text)
    _type(shell_text, " = 3")

    assert _up(shell_text) == "b = 2"
    assert _down(shell_text) == "c = 3"


def test_enter_restarts_browsing(shell_text):
    _type(shell_text, "c = 3")
    _up(shell_text)
    shell_text.perform_return(None)
    _prompt(shell_text)

    assert _down(shell_text) == ""
    assert _up(shell_text) == "b = 2"
    assert _down(shell_text) == ""
