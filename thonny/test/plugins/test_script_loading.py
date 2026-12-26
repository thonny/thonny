import sys
from pathlib import Path

import pytest

from thonny.common import ToplevelCommand, UserError
from thonny.plugins.cpython_backend.cp_back import MainCPythonBackend


@pytest.mark.parametrize("command", ["Run", "run", "Debug", "FastDebug", "debug"])
@pytest.mark.parametrize("filename", ["missing.py", "folder"])
def test_unreadable_script_preserves_shell_environment(
    command: str, filename: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "folder").mkdir()
    original_argv = ["shell"]
    monkeypatch.setattr(sys, "argv", original_argv)
    original_path = ["", *sys.path]
    monkeypatch.setattr(sys, "path", original_path[:])
    backend = object.__new__(MainCPythonBackend)
    backend._options = {}

    with pytest.raises(UserError) as error:
        getattr(backend, "_cmd_" + command)(
            ToplevelCommand(command, args=[filename], tty_mode=True)
        )

    assert filename in str(error.value)
    assert sys.argv is original_argv
    assert sys.path == original_path
