"""Find replacement fields without depending on the host Python's f-string grammar."""

import re

_STRING_START = re.compile(r"(?i)(?<![\w])(?:fr|rf|tr|rt|f|t|br|rb|r|u|b)?(?:'''|\"\"\"|'|\")")


def find_interpolated_strings(source):
    """Return (start, end, spans) for interpolated strings outside comments and strings.

    Spans are (tag, start, end); expression spans are subsequently colored using
    the regular Python syntax rules. Incomplete fields remain literal strings.
    """
    result = []
    i = 0
    while i < len(source):
        if source[i] == "#":
            newline = source.find("\n", i)
            i = len(source) if newline < 0 else newline
        else:
            match = _STRING_START.match(source, i)
            if match:
                end, spans, interpolated = _string(source, match)
                if interpolated:
                    result.append((i, end, spans))
                i = max(end, i + 1)
            else:
                i += 1
    return result


def _string(source, match):
    start, pos = match.span()
    head = match.group()
    quote = head[-3:] if head.endswith(('"""', "'''")) else head[-1]
    prefix = head[: -len(quote)].lower()
    interpolated = "f" in prefix or "t" in prefix
    spans = []
    incomplete_field = False
    while pos < len(source):
        if source.startswith(quote, pos):
            return pos + len(quote), spans, interpolated
        char = source[pos]
        if char == "\\":
            # A backslash escapes quotes, but never escapes replacement braces.
            pos += 1 if pos + 1 < len(source) and source[pos + 1] in "{}" else 2
        elif len(quote) == 1 and char == "\n":
            return pos, spans, interpolated
        elif interpolated and source.startswith("{{", pos):
            pos += 2
        elif interpolated and source.startswith("}}", pos):
            pos += 2
        elif interpolated and not incomplete_field and char == "{":
            field = _field(source, pos)
            if field is None:
                # Continue looking for the closing quote; the field stays literal.
                incomplete_field = True
                pos += 1
            else:
                pos, field_spans = field
                spans.extend(field_spans)
        else:
            pos += 1
    return len(source), spans, interpolated


def _field(source, start):
    pos = start + 1
    expression_start = pos
    stack = []
    nested = []
    while pos < len(source):
        c = source[pos]
        if c == "#":
            newline = source.find("\n", pos)
            if newline < 0:
                return None
            pos = newline + 1
            continue
        match = _STRING_START.match(source, pos)
        if match:
            end, spans, interpolated = _string(source, match)
            nested.append(("nested_string", pos, end))
            if interpolated:
                nested.extend(spans)
            pos = end
            continue
        if c in "([{":
            stack.append(c)
        elif c in ")]}":
            if stack:
                if "([{".index(stack[-1]) != ")]}".index(c):
                    return None
                stack.pop()
            elif c == "}":
                break
            else:
                return None
        elif not stack and (
            c == ":"
            and not source.startswith(":=", pos)
            or c == "!"
            and not source.startswith("!=", pos)
        ):
            break
        pos += 1
    if pos >= len(source) or stack:
        return None
    expr_end = pos
    # Debug '=' is literal, unlike comparison operators.
    stripped = source[expression_start:expr_end].rstrip()
    if stripped.endswith("=") and not stripped.endswith(("==", "!=", "<=", ">=", ":=")):
        expr_end = expression_start + len(stripped) - 1
        stripped = stripped[:-1].rstrip()
    if not stripped or stripped.endswith(
        ("+", "-", "*", "/", "%", ".", ":", "!", "=", "<", ">", "&", "|", "^", "~")
    ):
        return None
    spans = [
        ("fstring_brace", start, start + 1),
        ("fstring_expression", expression_start, expr_end),
    ] + nested
    if source[pos] == "!":
        if pos + 1 >= len(source) or source[pos + 1] not in "sra":
            return None
        spans.append(("fstring_brace", pos, pos + 2))
        pos += 2
    if pos < len(source) and source[pos] == ":":
        spans.append(("fstring_brace", pos, pos + 1))
        pos += 1
        while pos < len(source) and source[pos] != "}":
            if source[pos] == "{":
                field = _field(source, pos)
                if field is None:
                    return None
                pos, child_spans = field
                spans.extend(child_spans)
            else:
                pos += 1
    if pos >= len(source) or source[pos] != "}":
        return None
    spans.append(("fstring_brace", pos, pos + 1))
    return pos + 1, spans
