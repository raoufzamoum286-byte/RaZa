from compiler.analyzer import analyze


def test_valid_widening_and_text_concat():
    code = """
    num a : 5;
    dec b : a;
    dec c : a + 2.5;
    text msg : "hello " + "world";
    bool ok : a < c;
    if (ok) [
        sys.out(msg);
    ]
    """
    result = analyze(code)
    assert result["valid"] is True
    assert result["errors"] == []
    assert len(result["symbols"]) == 5


def test_duplicate_and_undeclared_variables():
    code = """
    num x : x + 1;
    num x : 2;
    y : 5;
    sys.in(z);
    """
    result = analyze(code)
    assert result["valid"] is False
    msgs = [e["message"] for e in result["errors"]]
    assert any("undeclared variable 'x'" in m for m in msgs)
    assert any("already declared" in m for m in msgs)
    assert any("undeclared variable 'y'" in m for m in msgs)
    assert any("undeclared variable 'z'" in m for m in msgs)


def test_type_mismatches_and_invalid_ops():
    code = """
    num a : 3.5;
    bool flag : 1;
    num b : 10 % 2.0;
    num c : 5 / 0;
    num d : 5 % 0;
    text s : "abc";
    num e : -s;
    if (a) [
        sys.out(a);
    ]
    for (s : 1 to 2.5) [
        sys.out(s);
    ]
    """
    result = analyze(code)
    assert result["valid"] is False
    msgs = [e["message"] for e in result["errors"]]
    assert any("cannot assign dec to num" in m for m in msgs)
    assert any("cannot assign num to bool" in m for m in msgs)
    assert any("operator '%' requires num" in m for m in msgs)
    assert any("division by zero" in m for m in msgs)
    assert any("modulo by zero" in m for m in msgs)
    assert any("unary '-' requires num or dec" in m for m in msgs)
    assert any("if condition must be bool" in m for m in msgs)
    assert any("for loop variable 's' must be num" in m for m in msgs)
    assert any("for end bound must be num" in m for m in msgs)
