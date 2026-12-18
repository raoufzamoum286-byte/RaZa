from compiler.lexer import scan


def test_empty_and_comments_only():
    tokens, errors = scan("   \n# line comment\n/* multi\nline */  ")
    assert errors == []
    assert len(tokens) == 1
    assert tokens[0].type == "EOF"
    assert tokens[0].line == 4


def test_keywords_and_identifiers():
    code = "num dec bool text true false if else while for to sys.in sys.out num1 _x_2"
    tokens, errors = scan(code)
    assert errors == []
    types = [t.type for t in tokens[:-1]]
    values = [t.value for t in tokens[:-1]]
    assert types == ["KEYWORD"] * 13 + ["ID", "ID"]
    assert values[-2:] == ["num1", "_x_2"]


def test_numbers_strings_and_operators():
    code = 'num a : 42; dec b : 3.14; text s : "hi\\n"; a : a-2; if (a <= b) []'
    tokens, errors = scan(code)
    assert errors == []
    pairs = [(t.type, t.value) for t in tokens[:-1]]
    assert ("INT_LIT", "42") in pairs
    assert ("FLOAT_LIT", "3.14") in pairs
    assert ("STRING_LIT", '"hi\\n"') in pairs
    assert ("ASSIGN", ":") in pairs
    assert ("ARITH_OP", "-") in pairs
    assert ("COMP_OP", "<=") in pairs
    assert ("LBRACK", "[") in pairs
    assert ("RBRACK", "]") in pairs


def test_line_and_column_tracking():
    code = "num x : 1;\n/* a\nb */ num y : 2;"
    tokens, errors = scan(code)
    assert errors == []
    y_tok = [t for t in tokens if t.value == "y"][0]
    assert y_tok.line == 3
    assert y_tok.column == 10


def test_lexical_errors():
    code = 'num x : 12.34.56;\nnum y : 3.;\ntext s : "unclosed\n@ /* open'
    tokens, errors = scan(code)
    messages = [e.message for e in errors]
    assert len(errors) == 5
    assert "malformed number '12.34.56'" in messages[0]
    assert "malformed number '3.'" in messages[1]
    assert "unterminated string literal" in messages[2]
    assert "unexpected character '@'" in messages[3]
    assert "unterminated multi-line comment" in messages[4]
