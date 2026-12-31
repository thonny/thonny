import os
import subprocess
import sys
import threading

import pytest

import thonny
from thonny.common import (
    DebuggerCommand,
    ToplevelCommand,
    parse_message,
    range_contains_smaller_or_equal,
    serialize_message,
)

LAUNCHER = os.path.join(
    os.path.dirname(thonny.__file__), "plugins", "cpython_backend", "cp_launcher.py"
)

GENERATOR_IN_LIST = """
x = [
    *(n for n in range(2)),
    *(n for n in range(2)),
]
"""

ITER_METHOD_IN_LIST = """
class C:
    def __iter__(self):
        return iter([1])

x = [*C(), len("")]
"""


def _step_into_all(source, work_dir):
    with open(os.path.join(work_dir, "prog.py"), "w", encoding="utf-8") as fp:
        fp.write(source)

    proc = subprocess.Popen(
        [sys.executable, "-u", "-B", LAUNCHER, work_dir, "{}"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        universal_newlines=True,
        env=dict(
            os.environ,
            HOME=work_dir,
            PYTHONPATH=os.path.dirname(os.path.dirname(thonny.__file__)),
        ),
    )

    def send(cmd):
        proc.stdin.write(serialize_message(cmd) + "\n")
        proc.stdin.flush()

    watchdog = threading.Timer(60, proc.kill)
    watchdog.start()
    try:
        send(
            ToplevelCommand(
                "Debug", args=["prog.py"], cmd_line="%Debug prog.py", tty_mode=True, breakpoints={}
            )
        )
        buffer = ""
        stepped = False
        for line in proc.stdout:
            if not buffer and not line.startswith("\x02"):
                continue
            buffer += line
            if buffer.count("\n") < int(buffer[1 : buffer.index(" ")]):
                continue

            msg = parse_message(buffer)
            buffer = ""
            if type(msg).__name__ == "ToplevelResponse" and stepped:
                return
            if type(msg).__name__ != "DebuggerResponse":
                continue

            stepped = True
            yield msg
            frame = msg["stack"][-1]
            send(
                DebuggerCommand(
                    "step_into",
                    frame_id=frame.id,
                    state=frame.event,
                    focus=frame.focus,
                    breakpoints={},
                    allow_stepping_back=False,
                )
            )

        raise AssertionError("Debugger stopped responding")
    finally:
        watchdog.cancel()
        proc.kill()
        proc.wait()


@pytest.mark.parametrize(
    "source", [GENERATOR_IN_LIST, ITER_METHOD_IN_LIST], ids=["generator", "iter_method"]
)
def test_root_expression_is_kept_after_nested_frame(source, tmp_path):
    for msg in _step_into_all(source, str(tmp_path)):
        frame = msg["stack"][0]
        if "expression" in frame.event:
            root = frame.current_root_expression
            assert range_contains_smaller_or_equal(root, frame.focus)
            for subrange, _ in frame.current_evaluations:
                assert range_contains_smaller_or_equal(root, subrange)
