from .lexer import scan
from .parser import parse
from .checker import check
from .syntax_tree import format_ast


def analyze(source):
    tokens, lex_errors = scan(source)
    visible_tokens = [tok.to_dict() for tok in tokens if tok.type != "EOF"]

    if lex_errors:
        return {
            "valid": False,
            "phases": {
                "lexical": "fail",
                "syntax": "skipped",
                "semantic": "skipped",
            },
            "tokens": visible_tokens,
            "ast_summary": "",
            "symbols": [],
            "errors": [err.to_dict() for err in lex_errors],
        }

    program, syntax_errors = parse(tokens)
    if syntax_errors:
        return {
            "valid": False,
            "phases": {
                "lexical": "pass",
                "syntax": "fail",
                "semantic": "skipped",
            },
            "tokens": visible_tokens,
            "ast_summary": "",
            "symbols": [],
            "errors": [err.to_dict() for err in syntax_errors],
        }

    symbols, semantic_errors = check(program)
    return {
        "valid": len(semantic_errors) == 0,
        "phases": {
            "lexical": "pass",
            "syntax": "pass",
            "semantic": "pass" if len(semantic_errors) == 0 else "fail",
        },
        "tokens": visible_tokens,
        "ast_summary": format_ast(program),
        "symbols": [sym.to_dict() for sym in symbols.values()],
        "errors": [err.to_dict() for err in semantic_errors],
    }
