"""
python -m arqa fetch                      download and check the reports
python -m arqa ask "question" [report-id] answer one question
python -m arqa eval [dev|test|all]        score the eval set, write results/eval.md
python -m arqa facts                      fact sheet for every report, with page citations
"""

import json
import sys
from pathlib import Path

from .corpus import ROOT, fetch, load_config, load_corpus


def fmt(value, unit):
    if isinstance(value, float):
        s = f"{value:,.2f}".rstrip("0").rstrip(".")
    else:
        s = str(value)
    return f"{s} {unit}" if unit and unit != "INR" else (f"INR {s}" if unit == "INR" else s)


FACTS = [
    ("Revenue from operations, consolidated", "What was {c}'s consolidated revenue from operations for FY{y}?"),
    ("Revenue from operations, previous year", "What was {c}'s consolidated revenue in FY{p}?"),
    ("Profit for the year, consolidated", "What was {c}'s consolidated profit for the year in FY{y}?"),
    ("Basic EPS, consolidated", "What was {c}'s consolidated basic EPS for FY{y}?"),
    ("Employee benefits expense", "What was {c}'s consolidated employee benefits expense in FY{y}?"),
    ("Total assets", "What were {c}'s total consolidated assets at March 31, {y}?"),
    ("Cash and cash equivalents", "What were {c}'s consolidated cash and cash equivalents at March 31, {y}?"),
    ("Statutory auditor", "Who is the statutory auditor of {c}?"),
    ("Chief executive officer", "Who is the CEO of {c}?"),
    ("Chief financial officer", "Who is the CFO of {c}?"),
]


def main(argv):
    cmd = argv[0] if argv else "help"
    if cmd == "fetch":
        for r in load_config():
            fetch(r)
    elif cmd == "ask":
        from .qa import Engine
        engine = Engine(load_corpus())
        a = engine.answer(argv[1], argv[2] if len(argv) > 2 else None)
        print(f"{fmt(a.value, a.unit)}")
        print(f"pages {', '.join(map(str, a.citations))} of {a.question.report_id}")
        print(f"evidence: {a.evidence}")
    elif cmd == "eval":
        from .evaluate import load_questions, report, run
        from .qa import Engine
        split = argv[1] if len(argv) > 1 else "all"
        qs = [q for q in load_questions() if split == "all" or q["split"] == split]
        engine = Engine(load_corpus({q["report"] for q in qs}))
        result = run(engine, qs)
        out = ROOT / "results"
        out.mkdir(exist_ok=True)
        name = "eval" if split == "all" else f"eval_{split}"
        (out / f"{name}.md").write_text(report(result, qs))
        (out / f"{name}.json").write_text(json.dumps(result, indent=1, default=str))
        for s, m in result["summary"].items():
            best = m["bm25+expand+rerank"]
            print(f"{s}: n={m['n']} hit@1={best['hit@1']:.2f} hit@5={best['hit@5']:.2f} "
                  f"answer={best['answer_acc']:.2f} citations={best['citation_ok']:.2f}")
        print(f"wrote {out / name}.md")
    elif cmd == "facts":
        from .qa import Engine
        reports = load_corpus()
        engine = Engine(reports)
        lines = ["# Fact sheet", "", "Every figure was extracted by the pipeline; page numbers are PDF pages.", ""]
        for rid, r in reports.items():
            lines += [f"## {r.company}, FY{r.fiscal_year}", "", "| item | value | pages |", "|---|---|---|"]
            for label, template in FACTS:
                a = engine.answer(template.format(c=r.company, y=r.fiscal_year, p=r.fiscal_year - 1), rid)
                lines.append(f"| {label} | {fmt(a.value, a.unit)} | {', '.join(map(str, a.citations))} |")
            lines.append("")
        out = ROOT / "results"
        out.mkdir(exist_ok=True)
        (out / "facts.md").write_text("\n".join(lines))
        print("\n".join(lines))
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
