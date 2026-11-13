from dataclasses import dataclass

import pytest

from arqa import evaluate
from arqa.corpus import ROOT
from arqa.index import BM25, tokens
from arqa.question import find_metric, find_year, parse


@dataclass
class R:
    id: str
    aliases: list


REPORTS = [R("wipro-fy26", ["wipro"]), R("persistent-fy26", ["persistent", "persistent systems"])]


@pytest.mark.parametrize("text,year", [
    ("FY2026", 2026), ("FY26", 2026), ("for FY2025-26?", 2026), ("FY 2024-25", 2025),
    ("fiscal 2026", 2026), ("year ended March 31, 2026", 2026), ("31 March 2025", 2025),
    ("31st March 2026", 2026), ("no year here", None),
])
def test_years(text, year):
    assert find_year(text) == year


@pytest.mark.parametrize("text,metric", [
    ("consolidated revenue from operations", "revenue"),
    ("basic earnings per share", "eps"),
    ("total dividend per share", "dividend"),
    ("other income", "other_income"),
    ("net profit for the year", "profit"),
    ("total consolidated assets", "total_assets"),
    ("total consolidated equity", "total_equity"),
    ("Who is the CFO", "cfo"),
    ("Who is the chief executive", "ceo"),
    ("statutory auditors", "auditor"),
    ("what is the weather", None),
])
def test_metrics(text, metric):
    m = find_metric(text)
    assert (m.name if m else None) == metric


def test_company_scope_and_previous_year():
    q = parse("What was Persistent's standalone revenue in the previous year?", REPORTS)
    assert q.report_id == "persistent-fy26"
    assert q.scope == "standalone"
    assert q.previous_year
    assert parse("Wipro consolidated revenue FY2026", REPORTS).scope == "consolidated"


def test_tokens():
    assert tokens("The Revenues from Operations were 1,23,456.50") == ["revenue", "operation", "123456.50"]


def test_bm25_prefers_the_page_with_rare_matching_terms():
    docs = ["revenue from operations 100", "other income revenue", "notes to accounts", "board report"]
    index = BM25(docs)
    assert index.top(tokens("revenue from operations"), 1)[0][0] == 0
    assert index.scores(tokens("nothing matches")) == [0.0] * 4


def test_answer_scoring():
    num = {"kind": "number", "answer": 158796.47}
    assert evaluate.correct(num, 158796.47)
    assert evaluate.correct(num, 158796)  # rounded in a highlights table
    assert not evaluate.correct(num, 158000)
    assert not evaluate.correct(num, None)
    eps = {"kind": "number", "answer": 12.60}
    assert evaluate.correct(eps, 12.6)
    assert not evaluate.correct(eps, 12.56)
    name = {"kind": "text", "answer": "Sanaulla Khan", "accept": ["M. Sanaulla Khan"]}
    assert evaluate.correct(name, "M. Sanaulla Khan")
    assert not evaluate.correct(name, "Khan")


def test_eval_file_is_well_formed():
    qs = evaluate.load_questions()
    assert len(qs) == len({q["id"] for q in qs}) == 60
    for q in qs:
        assert q["kind"] in ("number", "text")
        assert q["split"] in ("dev", "test", "test2")
        assert q["gold_pages"] == sorted(set(q["gold_pages"]))


@pytest.mark.skipif(not (ROOT / "data" / "wipro-fy26.pdf").exists(), reason="needs the PDFs: python -m arqa fetch")
def test_full_eval_on_the_real_reports():
    from arqa.corpus import load_corpus
    from arqa.qa import Engine

    qs = evaluate.load_questions()
    result = evaluate.run(Engine(load_corpus()), qs)
    summary = result["summary"]["all"]
    s = summary["bm25+expand+rerank"]
    assert s["answer_acc"] >= 0.95
    assert s["hit@5"] >= 0.95
    # the ablation the README reports: each retrieval step helps
    assert summary["bm25"]["hit@1"] < summary["bm25+expand"]["hit@1"] < s["hit@1"]
