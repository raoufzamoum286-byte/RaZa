from pathlib import Path
from compiler.analyzer import analyze


samples_dir = Path(__file__).parent / "samples"


def read_sample(name):
    return (samples_dir / name).read_text(encoding="utf-8")


def test_valid_samples():
    for name in ("01_declarations_arithmetic.raza", "02_io_and_loops.raza"):
        result = analyze(read_sample(name))
        assert result["valid"] is True
        assert result["errors"] == []
        assert result["phases"] == {
            "lexical": "pass",
            "syntax": "pass",
            "semantic": "pass",
        }
        assert len(result["tokens"]) > 0
        assert len(result["symbols"]) > 0
        assert result["ast_summary"] != ""


def test_lexical_error_sample():
    result = analyze(read_sample("03_lexical_error.raza"))
    assert result["valid"] is False
    assert result["phases"]["lexical"] == "fail"
    assert result["phases"]["syntax"] == "skipped"
    assert result["phases"]["semantic"] == "skipped"
    assert len(result["errors"]) == 3


def test_syntax_error_sample():
    result = analyze(read_sample("04_syntax_error.raza"))
    assert result["valid"] is False
    assert result["phases"]["lexical"] == "pass"
    assert result["phases"]["syntax"] == "fail"
    assert result["phases"]["semantic"] == "skipped"
    assert len(result["errors"]) >= 2


def test_semantic_error_sample():
    result = analyze(read_sample("05_semantic_error.raza"))
    assert result["valid"] is False
    assert result["phases"]["lexical"] == "pass"
    assert result["phases"]["syntax"] == "pass"
    assert result["phases"]["semantic"] == "fail"
    assert len(result["errors"]) >= 5
