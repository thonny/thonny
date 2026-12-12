import unittest

from thonny.fstring_highlighting import find_interpolated_strings


def tagged(source):
    return [
        (tag, source[start:end])
        for _, _, spans in find_interpolated_strings(source)
        for tag, start, end in spans
    ]


class FStringHighlightingTest(unittest.TestCase):
    def test_fields_conversions_specs_and_debug(self):
        source = 'f"{value!r:>{width}} {item=}"'
        self.assertEqual(
            tagged(source),
            [
                ("fstring_brace", "{"),
                ("fstring_expression", "value"),
                ("fstring_brace", "!r"),
                ("fstring_brace", ":"),
                ("fstring_brace", "{"),
                ("fstring_expression", "width"),
                ("fstring_brace", "}"),
                ("fstring_brace", "}"),
                ("fstring_brace", "{"),
                ("fstring_expression", "item"),
                ("fstring_brace", "}"),
            ],
        )

    def test_nested_same_quote_and_dictionary(self):
        source = 'f"{f"{data["key"]}"} { {"a": 3} }"'
        spans = tagged(source)
        self.assertIn(("fstring_expression", 'data["key"]'), spans)
        self.assertIn(("fstring_expression", ' {"a": 3} '), spans)
        self.assertEqual(find_interpolated_strings(source)[0][1], len(source))

    def test_escapes_and_prefixes(self):
        for prefix in ("f", "F", "rf", "Fr", "t", "Tr", "rT"):
            with self.subTest(prefix=prefix):
                self.assertEqual(
                    tagged(prefix + '"{{literal}} {len(x)}"'),
                    [
                        ("fstring_brace", "{"),
                        ("fstring_expression", "len(x)"),
                        ("fstring_brace", "}"),
                    ],
                )

    def test_backslash_does_not_escape_a_field(self):
        self.assertIn(("fstring_expression", "x"), tagged('fr"\\{x}"'))

    def test_comments_and_ordinary_strings_are_skipped(self):
        self.assertEqual(find_interpolated_strings('# f"{x}"\n"f\\"{x}\\""'), [])

    def test_incomplete_field_stays_literal(self):
        for source in ('f"{', 'f"{x +}"', 'f"{x!q}"', 'f"{x:{w}"'):
            with self.subTest(source=source):
                self.assertEqual(tagged(source), [])

    def test_tuple_expression(self):
        self.assertIn(("fstring_expression", "x,"), tagged('f"{x,}"'))

    def test_multiline_expression(self):
        source = 'f"""{(\n  1 +\n  2\n)}"""'
        self.assertIn(("fstring_expression", "(\n  1 +\n  2\n)"), tagged(source))


class ColorerIntegrationTest(unittest.TestCase):
    def setUp(self):
        import tkinter as tk

        from thonny.plugins.coloring import SyntaxColorer

        try:
            self.root = tk.Tk()
        except tk.TclError as e:
            self.skipTest(str(e))
        self.root.withdraw()
        self.text = tk.Text(self.root)
        for tag in (
            "string3",
            "tab",
            "unclosed_expression",
            "open_string3",
            "open_string",
            "sel",
            "builtin",
            "function_call",
            "class_definition",
            "definition",
            "function_definition",
        ):
            self.text.tag_configure(tag)
        self.colorer = SyntaxColorer(self.text)

    def tearDown(self):
        self.root.destroy()

    def test_nested_tokens_and_removing_prefix(self):
        source = 'f"{len(x) + 42} {f"{sum([1, 2])}"}"'
        self.text.insert("1.0", source)
        self.colorer._update_interpolated_strings("1.0", "end")
        for word, tag in (("len", "builtin"), ("42", "number"), ("sum", "builtin")):
            tags = self.text.tag_names("1.%d" % source.index(word))
            self.assertIn(tag, tags)
            self.assertNotIn("string", tags)
        self.assertIn("fstring_brace", self.text.tag_names("1.2"))
        self.text.delete("1.0", "1.1")
        self.colorer._update_interpolated_strings("1.0", "end")
        self.assertNotIn("fstring_brace", self.text.tag_names("1.1"))
        self.assertIn("string", self.text.tag_names("1.1"))


if __name__ == "__main__":
    unittest.main()
