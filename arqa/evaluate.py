"""Score retrieval and answers against eval/questions.jsonl."""

import json
import re
from pathlib import Path

from .corpus import ROOT
from .qa import VARIANTS, Engine

KS = (1, 3, 5, 10)


def load_questions(path: Path = ROOT / "eval" / "questions.jsonl") -> list[dict]:
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9& ]", "", re.sub(r"\s+", " ", s.lower())).strip()


def correct(item: dict, value) -> bool:
    if value is None:
        return False
    if item["kind"] == "number":
        if isinstance(value, str):
            return False
        gold = float(item["answer"])
        return abs(value - gold) <= max(0.006, 1e-4 * abs(gold))
    pred = norm(str(value))
    for gold in [item["answer"], *item.get("accept", [])]:
        g = norm(gold)
        if pred == g or (len(pred.split()) >= 2 and (pred in g or g in pred)):
            return True
    return False


def run(engine: Engine, questions: list[dict]) -> dict:
    rows = []
    for item in questions:
        gold = set(item["gold_pages"])
        row = {"id": item["id"], "split": item["split"], "kind": item["kind"]}
        for v in VARIANTS:
            a = engine.answer(item["question"], item["report"], variant=v, k=10)
            first = next((i + 1 for i, p in enumerate(a.ranked) if p in gold), None)
            row[v] = {
                "rank": first,
                "correct": correct(item, a.value),
                "value": a.value,
                "citations": a.citations,
                "cited_ok": bool(a.citations) and all(p in gold for p in a.citations),
            }
        rows.append(row)
    return {"rows": rows, "summary": summarise(rows)}


def summarise(rows: list[dict]) -> dict:
    out = {}
    splits = sorted({r["split"] for r in rows}) + ["all"]
    for split in splits:
        sel = [r for r in rows if split == "all" or r["split"] == split]
        if not sel:
            continue
        s = {"n": len(sel)}
        for v in VARIANTS:
            ranks = [r[v]["rank"] for r in sel]
            s[v] = {
                **{f"hit@{k}": sum(1 for x in ranks if x and x <= k) / len(sel) for k in KS},
                "mrr@10": sum(1 / x for x in ranks if x) / len(sel),
                "answer_acc": sum(r[v]["correct"] for r in sel) / len(sel),
                "citation_ok": sum(r[v]["cited_ok"] for r in sel if r[v]["citations"])
                / max(1, sum(1 for r in sel if r[v]["citations"])),
            }
        out[split] = s
    return out


def report(result: dict, questions: list[dict]) -> str:
    by_id = {q["id"]: q for q in questions}
    out = ["# Evaluation", ""]
    for split, s in result["summary"].items():
        out += [f"## {split} ({s['n']} questions)", "",
                "| retrieval | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 | answer accuracy | citations on a gold page |",
                "|---|---|---|---|---|---|---|---|"]
        for v in VARIANTS:
            m = s[v]
            out.append(f"| {v} | " + " | ".join(f"{m[c]:.2f}" for c in
                       ("hit@1", "hit@3", "hit@5", "hit@10", "mrr@10", "answer_acc", "citation_ok")) + " |")
        out.append("")
    best = VARIANTS[-1]
    out += [f"## Per question ({best})", "",
            "| id | question | gold | answer | cited pages | first gold page in ranking |", "|---|---|---|---|---|---|"]
    for r in result["rows"]:
        q = by_id[r["id"]]
        a = r[best]
        mark = "" if a["correct"] else " (wrong)"
        out.append(f"| {r['id']} | {q['question']} | {q['answer']} | {a['value']}{mark} | "
                   f"{', '.join(map(str, a['citations']))} | {a['rank'] or 'not in top 10'} |")
    return "\n".join(out) + "\n"
