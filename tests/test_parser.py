from compiler.lexer import scan
from compiler.parser import parse
from compiler.syntax_tree import BinOpNode, DeclNode, IfNode, UnaryOpNode, format_ast


def parse_code(code):
    tokens, lex_errors = scan(code)
    assert lex_errors == []
    return parse(tokens)


def test_valid_program_and_precedence():
    code = """
    num x : 1 + 2 * 3;
    num y : --x;
    dec z;
    sys.in(x);
    if (x >= 5) [
        sys.out(x);
    ] else [
        while (x > 0) [
            x : x - 1;
        ]
    ]
    for (x : 1 to 10) [
        sys.out(x);
    ]
    """
    program, errors = parse_code(code)
    assert errors == []
    assert len(program.statements) == 6
    first = program.statements[0]
    assert isinstance(first, DeclNode)
    assert isinstance(first.value, BinOpNode)
    assert first.value.op == "+"
    assert isinstance(first.value.right, BinOpNode)
    assert first.value.right.op == "*"
    second = program.statements[1]
    assert isinstance(second.value, UnaryOpNode)
    assert isinstance(program.statements[4], IfNode)
    assert "program" in format_ast(program)


def test_missing_semicolon_and_recovery():
    code = """
    num a : 1
    num b : 2;
    """
    program, errors = parse_code(code)
    assert len(errors) == 1
    assert "expected semi" in errors[0].message


def test_incomplete_expressions_and_blocks():
    for bad in [
        "num a : 1 +;",
        "num a : (1 + 2;",
        "if (a > 1) [ sys.out(a);",
        "for (i : 1 5) [ sys.out(i); ]",
    ]:
        _, errors = parse_code(bad)
        assert len(errors) >= 1
