import os

from thonny.common import path_startswith


def test_path_startswith():
    assert path_startswith("/kala/pala", "/kala")
    assert path_startswith("/kala/pala", "/kala/")

    assert not path_startswith("/kala/pala", "/pala")
    assert not path_startswith("/kalapala/pala", "/kala")

    if os.name == "nt":
        assert path_startswith("/kala/pala", "/KALA")
    else:
        assert not path_startswith("/kala/pala", "/KALA")

    if os.name == "nt":
        assert path_startswith("C:\\foo\\bar", "C:\\foo")
        assert path_startswith("C:\\foo", "C:\\")
        assert path_startswith("C:/foo", "C:\\")
        assert path_startswith("C:\\foo", "C:/")

        assert path_startswith("C:\\foo\\dir\\file", "C:\\foo")
        assert path_startswith("C:/foo\\dir\\file", "c:\\FOO")
        assert path_startswith("c:\\FOO\\dir\\file", "C:/foo")

        assert path_startswith("C:\\FOO\\dir\\dir2\\..\\ee", "C:/foo/dir/ee")

        assert path_startswith("c:\\foo\\bar.txt/kala\\pala", "C:\\foo\\bar.txt/kala")
        assert path_startswith("c:\\foo\\bar.txt/kala\\pala", "C:\\")

        assert not path_startswith("C:\\kalapala\\pala", "C:\\kala")


def test_parse_message_round_trip():
    import math

    from thonny.common import (
        BackendEvent,
        DistInfo,
        FrameInfo,
        InlineResponse,
        OscEvent,
        TextRange,
        ToplevelCommand,
        ToplevelResponse,
        ValueInfo,
        parse_message,
        serialize_message,
    )

    messages = [
        ToplevelResponse(cwd="/home/user", sequence=1),
        BackendEvent("Output", data="hello\nworld", stream_name="stdout"),
        OscEvent("some text"),
        InlineResponse("get_globals", globals={"x": ValueInfo(123, "1")}),
        ToplevelCommand("Run", ["script.py", "--flag"], cwd="/tmp"),
        ToplevelResponse(
            frame=FrameInfo(
                id=1,
                filename="script.py",
                module_name="__main__",
                code_name="<module>",
                source="x = 1\n",
                lineno=1,
                firstlineno=1,
                in_library=False,
                locals={"x": ValueInfo(2, "1")},
                globals={},
                freevars={},
                event="line",
                focus=TextRange(1, 0, 1, 5),
                node_tags=set(),
                current_statement=None,
                current_root_expression=None,
                current_evaluations=[(TextRange(1, 0, 1, 1), ValueInfo(3, "1"))],
            )
        ),
        InlineResponse(
            "get_distributions",
            dists=[DistInfo(name="thonny", version="5.0", classifiers=["a", "b"])],
        ),
        ToplevelResponse(values=[1, -2.5, float("inf"), float("-inf"), 1 + 2j, -1 - 2j]),
        ToplevelResponse(values={"a": {1, 2}, "b": (3, 4), "c": b"bytes", "d": ...}),
    ]

    for msg in messages:
        parsed = parse_message(serialize_message(msg))
        assert type(parsed) is type(msg)
        assert parsed.__dict__.keys() == msg.__dict__.keys()
        for key, value in msg.__dict__.items():
            assert repr(getattr(parsed, key)) == repr(value), key

    # DataFrames may contain nan, which reprs as a bare name
    parsed = parse_message(serialize_message(ToplevelResponse(value=float("nan"))))
    assert math.isnan(parsed.value)


def test_parse_message_rejects_code_execution():
    import pytest

    from thonny.common import MESSAGE_MARKER, parse_message

    payloads = [
        "__import__('os').system('echo pwned')",
        "Record(x=__import__('os').getcwd())",
        "Record(x=(1).__class__)",
        "Record(x=[].__class__.__base__.__subclasses__())",
        "Record(x=open('/etc/passwd').read())",
        "Record(x=eval('1 + 1'))",
        "Record(x=1 + 1)",
        "Record(x='a' * 3)",
        "Record(x=[i for i in range(3)])",
        "Record(x=lambda: 1)",
        "Record(**{'x': 1})",
        "Record(x=1, x=2)",
        "UnknownClass(x=1)",
        "Record(x=some_name)",
        "Record(x={'a': 1}['a'])",
        "[1, 2, 3]",
        "42",
    ]

    for payload in payloads:
        with pytest.raises((ValueError, SyntaxError, AssertionError)):
            parse_message(MESSAGE_MARKER + "1 " + payload)


def test_parse_message_rejects_deeply_nested_message():
    import pytest

    from thonny.common import MESSAGE_MARKER, parse_message

    payload = "Record(x=" + "[" * 500 + "]" * 500 + ")"
    with pytest.raises((ValueError, SyntaxError)):
        parse_message(MESSAGE_MARKER + "1 " + payload)
