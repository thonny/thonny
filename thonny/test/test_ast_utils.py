import ast

from thonny.ast_utils import extract_text_range, mark_text_ranges


def _get_segments(data, text):
    root = ast.parse(data)
    mark_text_ranges(root, data)
    return [
        extract_text_range(text, node)
        for node in ast.walk(root)
        if isinstance(node, (ast.Assign, ast.Constant))
    ]


def test_mark_text_ranges_of_bytes_source():
    # The debugger gets the source of imported modules as bytes
    source = 'a = "õ"\nb = 2\n'

    assert _get_segments(source.encode("utf-8"), source) == ['a = "õ"', "b = 2", '"õ"', "2"]


def test_mark_text_ranges_of_bytes_source_with_declared_encoding():
    source = '# coding: latin-1\na = "õ"\nb = 2\n'

    assert _get_segments(source.encode("latin-1"), source) == ['a = "õ"', "b = 2", '"õ"', "2"]
