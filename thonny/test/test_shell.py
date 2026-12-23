from unittest.mock import MagicMock, patch

import pytest

from thonny.shell import ShellText


def _submit(cmd_line: str) -> tuple[MagicMock, MagicMock, MagicMock]:
    shell_text = MagicMock()
    shell_text._command_history = []
    runner = MagicMock()
    runner.is_waiting_toplevel_command.return_value = True
    workbench = MagicMock()
    workbench.get_option.return_value = False

    with (
        patch("thonny.shell.get_runner", return_value=runner),
        patch("thonny.shell.get_workbench", return_value=workbench),
    ):
        ShellText._submit_input(shell_text, cmd_line)

    return shell_text, runner, workbench


@pytest.mark.parametrize("command_name", ["Run", "run", "Debug", "debug", "FastDebug"])
def test_run_magic_without_arguments_is_sent_to_backend(command_name: str) -> None:
    shell_text, runner, workbench = _submit(f"%{command_name}\n")

    workbench.report_exception.assert_not_called()
    runner.send_command.assert_called_once()
    cmd = runner.send_command.call_args.args[0]
    assert cmd.name == command_name
    assert cmd.args == []
    assert shell_text._last_main_file is None


def test_run_magic_remembers_main_file() -> None:
    shell_text, runner, _ = _submit("%Run hello.py arg\n")

    assert runner.send_command.call_args.args[0].args == ["hello.py", "arg"]
    assert shell_text._last_main_file == "hello.py"
