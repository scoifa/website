"""Find external dependencies in the starter's inline CSS."""

import re


ESCAPE = r"\\(?:[\da-fA-F]{1,6}(?:\r\n|[\t\n\r\f ])?|[^\r\n\f])"
TOKENS = re.compile(
    rf"/\*.*?(?:\*/|$)|\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'"
    rf"|@?(?:[\w-]|{ESCAPE})+|[^\s]",
    re.DOTALL,
)


def unescape(token):
    def replace(match):
        value = match[0][1:]
        if re.fullmatch(r"[\da-fA-F]{1,6}\s*", value):
            number = int(value.rstrip(), 16)
            return chr(number) if 0 < number <= 0x10FFFF else "\ufffd"
        return value

    return re.sub(ESCAPE, replace, token)


def offline_css_errors(source):
    tokens = [token for token in TOKENS.findall(source) if not token.startswith("/*")]
    for index, token in enumerate(tokens):
        name = unescape(token).lower()
        if name == "@import":
            yield "CSS @import requires a stylesheet; put its rules in the starter"
        if name != "url" or tokens[index + 1:index + 2] != ["("]:
            continue
        try:
            end = tokens.index(")", index + 2)
        except ValueError:
            yield "CSS url() is missing a closing parenthesis"
            continue
        value = unescape("".join(tokens[index + 2:end]).strip("\"'"))
        if value and not value.lower().startswith(("data:", "#")):
            yield f"CSS url({value!r}) must use an inline data URL or a fragment"
