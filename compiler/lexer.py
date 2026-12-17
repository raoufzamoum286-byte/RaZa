import re
from .tokens import Token, CompilerError


keywords = {
    "num",
    "dec",
    "bool",
    "text",
    "true",
    "false",
    "if",
    "else",
    "while",
    "for",
    "to",
}

# ordered by priority so longer and special tokens match first
patterns = [
    ("MULTI_COMMENT", re.compile(r"/\*[\s\S]*?\*/")),
    ("UNCLOSED_COMMENT", re.compile(r"/\*[\s\S]*")),
    ("LINE_COMMENT", re.compile(r"#[^\n]*")),
    ("NEWLINE", re.compile(r"\n")),
    ("SPACE", re.compile(r"[ \t\r]+")),
    ("STRING_LIT", re.compile(r'"(?:\\.|[^"\n])*"')),
    ("UNCLOSED_STRING", re.compile(r'"(?:\\.|[^"\n])*')),
    ("BAD_NUMBER", re.compile(r"[0-9]+\.[0-9]*\.[0-9.]*|[0-9]+\.(?![0-9])")),
    ("FLOAT_LIT", re.compile(r"[0-9]+\.[0-9]+")),
    ("INT_LIT", re.compile(r"[0-9]+")),
    ("IO_KEYWORD", re.compile(r"sys\.(?:in|out)\b")),
    ("ID", re.compile(r"[a-zA-Z_][a-zA-Z0-9_]*")),
    ("COMP_OP", re.compile(r"==|!=|<=|>=|<|>")),
    ("ASSIGN", re.compile(r":")),
    ("ARITH_OP", re.compile(r"[+\-*/%]")),
    ("LPAREN", re.compile(r"\(")),
    ("RPAREN", re.compile(r"\)")),
    ("LBRACK", re.compile(r"\[")),
    ("RBRACK", re.compile(r"\]")),
    ("SEMI", re.compile(r";")),
    ("ERROR", re.compile(r".")),
]


def scan(source):
    tokens = []
    errors = []
    pos = 0
    line = 1
    column = 1
    length = len(source)

    while pos < length:
        tok_type = None
        value = ""

        for name, regex in patterns:
            match = regex.match(source, pos)
            if match:
                tok_type = name
                value = match.group(0)
                break

        if tok_type == "NEWLINE":
            line += 1
            column = 1
        elif tok_type == "SPACE" or tok_type == "LINE_COMMENT":
            column += len(value)
        elif tok_type == "MULTI_COMMENT":
            newlines = value.count("\n")
            if newlines > 0:
                line += newlines
                column = len(value) - value.rfind("\n")
            else:
                column += len(value)
        elif tok_type == "UNCLOSED_COMMENT":
            errors.append(
                CompilerError("lexical", "unterminated multi-line comment", line, column)
            )
            newlines = value.count("\n")
            if newlines > 0:
                line += newlines
                column = len(value) - value.rfind("\n")
            else:
                column += len(value)
        elif tok_type == "UNCLOSED_STRING":
            errors.append(
                CompilerError("lexical", "unterminated string literal", line, column)
            )
            column += len(value)
        elif tok_type == "BAD_NUMBER":
            errors.append(
                CompilerError("lexical", f"malformed number '{value}'", line, column)
            )
            column += len(value)
        elif tok_type == "ERROR":
            errors.append(
                CompilerError("lexical", f"unexpected character '{value}'", line, column)
            )
            column += 1
        else:
            if tok_type == "IO_KEYWORD":
                tok_type = "KEYWORD"
            elif tok_type == "ID" and value in keywords:
                tok_type = "KEYWORD"

            tokens.append(Token(tok_type, value, line, column))
            column += len(value)

        pos += len(value)

    tokens.append(Token("EOF", "", line, column))
    return tokens, errors
