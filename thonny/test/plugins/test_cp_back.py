import sys

import pytest

from thonny.common import ToplevelCommand, UserError
from thonny.plugins.cpython_backend.cp_back import MainCPythonBackend


@pytest.mark.parametrize("command_name", ["Run", "run", "Debug", "debug", "FastDebug"])
def test_run_commands_without_arguments_raise_user_error(
    command_name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "path", sys.path[:])
    backend = object.__new__(MainCPythonBackend)
    handler = getattr(backend, "_cmd_" + command_name)

    with pytest.raises(UserError, match="takes at least one argument"):
        handler(ToplevelCommand(command_name, args=[], tty_mode=True))
