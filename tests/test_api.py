from app import AnalyzeRequest, list_samples, run_analysis


def test_samples_endpoint():
    data = list_samples()
    names = [item["name"] for item in data["samples"]]
    assert len(names) == 5
    assert "01_declarations_arithmetic.raza" in names
    assert "05_semantic_error.raza" in names


def test_analyze_endpoint():
    ok = run_analysis(AnalyzeRequest(source="num x : 5; sys.out(x);"))
    assert ok["valid"] is True
    assert ok["errors"] == []

    bad = run_analysis(AnalyzeRequest(source="num x : 3.5;"))
    assert bad["valid"] is False
    assert bad["errors"][0]["phase"] == "semantic"
