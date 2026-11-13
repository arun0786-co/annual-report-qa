"""Question in, answer with page citations out."""

import re
from collections import defaultdict
from dataclasses import dataclass, field

from . import extract
from .corpus import Report
from .index import BM25, tokens
from .question import Question, parse

# Retrieval variants compared in the evaluation
VARIANTS = ("bm25", "bm25+expand", "bm25+expand+rerank")


@dataclass
class Answer:
    question: Question
    value: float | str | None
    unit: str | None
    citations: list[int]  # PDF page numbers, best first
    evidence: str = ""
    ranked: list[int] = field(default_factory=list)  # retrieved pages, best first


class Engine:
    def __init__(self, reports: dict[str, Report]):
        self.reports = reports
        self.index = {rid: BM25([p.text for p in r.pages]) for rid, r in reports.items()}

    def query_tokens(self, q: Question, variant: str) -> list[str]:
        report = self.reports[q.report_id]
        names = set(tokens(" ".join(report.aliases + [report.company])))
        toks = [t for t in tokens(q.text) if t not in names]
        if variant != "bm25" and q.metric:
            toks += tokens(q.metric.expand)
            if q.metric.kind == "line":
                toks += [q.scope]
        return toks

    def retrieve(self, q: Question, variant: str = "bm25+expand+rerank", k: int = 10) -> list[int]:
        report = self.reports[q.report_id]
        hits = self.index[q.report_id].top(self.query_tokens(q, variant), 40)
        if variant != "bm25+expand+rerank" or not q.metric:
            return [report.pages[i].number for i, _ in hits[:k]]
        rescored = []
        for rank, (i, s) in enumerate(hits):
            text = report.pages[i].text
            rescored.append((s * (1 + structure_bonus(q, text)), rank, report.pages[i].number))
        rescored.sort(key=lambda x: (-x[0], x[1]))
        return [n for _, _, n in rescored[:k]]

    def answer(self, text: str, report_id: str | None = None, variant: str = "bm25+expand+rerank",
               k: int = 10) -> Answer:
        q = parse(text, self.reports.values())
        if report_id:
            q.report_id = report_id
        if q.report_id is None:
            raise ValueError("could not tell which company the question is about")
        report = self.reports[q.report_id]
        ranked = self.retrieve(q, variant, k)
        if q.metric is None:
            return Answer(q, None, None, ranked[:1], best_passage(report, ranked, q), ranked)

        target = q.year
        if q.previous_year:
            target = report.fiscal_year - 1
        cands: list[extract.Candidate] = []
        for rank, n in enumerate(ranked):
            text = report.pages[n - 1].text
            weight = 1.0 / (rank + 1)
            m = q.metric
            if m.kind == "line":
                found = extract.statement_rows(n, text, m.label, target, report.fiscal_year, m.max_value)
                scope = extract.page_scope(text)
                for c in found:
                    c.score = weight + (0.5 if scope == q.scope else -0.5 if scope else 0.0)
            elif m.kind == "dividend":
                found = extract.dividends(n, text, dividend_kind(q.text), target or report.fiscal_year)
                for c in found:
                    c.score += weight
            elif m.kind == "auditor":
                found = extract.auditors(n, text)
            else:
                found = extract.people(n, text, m.role)
            if m.kind in ("auditor", "role"):
                for c in found:
                    c.score = weight
            cands += found
        if not cands and q.metric.fallback_role:
            for rank, n in enumerate(ranked):
                for c in extract.people(n, report.pages[n - 1].text, q.metric.fallback_role):
                    c.score = 1.0 / (rank + 1)
                    cands.append(c)
        if not cands:
            return Answer(q, None, None, [], "", ranked)

        if q.metric.kind in ("auditor", "role"):
            # several pages usually name the same person: vote, weighted by rank
            votes: dict[str, float] = defaultdict(float)
            for c in cands:
                votes[c.value] += c.score
            value = max(votes, key=votes.get)
            best = next(c for c in cands if c.value == value)
        else:
            best = max(cands, key=lambda c: c.score)
            value = best.value
        citations = []
        for c in sorted(cands, key=lambda c: -c.score):
            if c.value == value and c.page not in citations:
                citations.append(c.page)
        return Answer(q, value, q.metric.unit or best.unit, citations[:3], best.line, ranked)


def dividend_kind(text: str) -> str | None:
    for kind in ("final", "interim", "total"):
        if re.search(rf"\b{kind}\b", text, re.I):
            return kind
    return None


def structure_bonus(q: Question, text: str) -> float:
    """Favour pages that hold what the question needs, in the form it usually takes."""
    m = q.metric
    bonus = 0.0
    if m.kind == "line":
        rows = extract.statement_rows(0, text, m.label, None, 9999)
        if rows:
            bonus += 1.0
        scope = extract.page_scope(text)
        if scope == q.scope:
            bonus += 0.5
        elif scope:
            bonus -= 0.5
        # Indian statutory accounts are under Ind AS; some reports repeat them under IFRS
        if re.search(r"\bIFRS\b", text[:400]):
            bonus -= 0.5
    elif m.kind == "role":
        if extract.people(0, text, m.role):
            bonus += 1.0
    elif m.kind == "auditor":
        if extract.auditors(0, text):
            bonus += 1.0
    elif m.kind == "dividend":
        if extract.dividends(0, text, None):
            bonus += 1.0
    return bonus


def best_passage(report: Report, ranked: list[int], q: Question) -> str:
    if not ranked:
        return ""
    want = set(tokens(q.text))
    text = extract.flat(report.pages[ranked[0] - 1].text)
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return max(sentences, key=lambda s: len(want & set(tokens(s))), default="")[:300]
