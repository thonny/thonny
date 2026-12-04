from thonny.running import _ends_with_incomplete_ansi_code


def test_ends_with_incomplete_ansi_code():
    assert not _ends_with_incomplete_ansi_code("")
    assert not _ends_with_incomplete_ansi_code("plain text")

    # CSI sequences
    assert _ends_with_incomplete_ansi_code("\x1b[")
    assert _ends_with_incomplete_ansi_code("\x1b[31")
    assert not _ends_with_incomplete_ansi_code("\x1b[31m")
    assert not _ends_with_incomplete_ansi_code("\x1b[31mred")

    # OSC sequences
    assert _ends_with_incomplete_ansi_code("\x1b]0;title")
    assert not _ends_with_incomplete_ansi_code("\x1b]0;title\a")


def test_ends_with_incomplete_ansi_code_after_other_output():
    # the escape sequence doesn't need to be at the start of the data
    assert _ends_with_incomplete_ansi_code("hello \x1b[")
    assert _ends_with_incomplete_ansi_code("hello \x1b[31")
    assert not _ends_with_incomplete_ansi_code("hello \x1b[31m")
    assert _ends_with_incomplete_ansi_code("\x1b[31mred\x1b[0")
    assert not _ends_with_incomplete_ansi_code("\x1b[31mred\x1b[0m")

    assert _ends_with_incomplete_ansi_code("hello \x1b]0;title")
    assert not _ends_with_incomplete_ansi_code("hello \x1b]0;title\x1b\\")
