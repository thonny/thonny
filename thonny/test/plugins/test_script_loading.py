import sys
from pathlib import Path

import pytest

from thonny.common import ToplevelCommand, UserError
from thonny.plugins.cpython_backend.cp_back import MainCPythonBackend


def test_run_missing_file_reports_user_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", sys.argv[:])
    monkeypatch.setattr(sys, "path", sys.path[:])
    backend = object.__new__(MainCPythonBackend)
    backend._options = {}

    with pytest.raises(UserError, match=r"missing\.py"):
        backend._cmd_Run(ToplevelCommand("Run", args=["missing.py"], tty_mode=True))
