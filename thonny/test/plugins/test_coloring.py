from unittest.mock import Mock

import pytest

from thonny.plugins.coloring import SyntaxColorer


@pytest.mark.parametrize("literal", ['\'"""\'', "\"'''\""])
def test_triple_quotes_in_single_line_string(literal):
    text = Mock()
    text.get.return_value = f"s = {literal}\nprint(s)\n"
    colorer = SyntaxColorer(text)

    colorer._update_multiline_tokens("1.0", "end")

    text.tag_add.assert_not_called()


@pytest.mark.parametrize("prefix", ['s = \'"""\'\nt = ', "# don't continue \\\nt = "])
def test_multiline_string_after_quoted_text(prefix):
    text = Mock()
    literal = "'''a\nb'''"
    text.get.return_value = prefix + literal + "\n"
    colorer = SyntaxColorer(text)

    colorer._update_multiline_tokens("1.0", "end")

    text.tag_add.assert_called_once_with(
        "string3", f"1.0+{len(prefix)}c", f"1.0+{len(prefix + literal)}c"
    )
